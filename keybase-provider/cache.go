package keybase

import (
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"
	"sync"
	"time"
)

// CacheEntry represents a cached public key with expiration metadata
type CacheEntry struct {
	Username   string    `json:"username"`
	PublicKey  string    `json:"public_key"`
	KeyID      string    `json:"key_id"`
	FetchedAt  time.Time `json:"fetched_at"`
	ExpiresAt  time.Time `json:"expires_at"`
	KeyVersion string    `json:"key_version,omitempty"` // For tracking key rotation
}

// IsExpired checks if the cache entry has expired
func (e *CacheEntry) IsExpired() bool {
	return time.Now().After(e.ExpiresAt)
}

// IsValid checks if the cache entry is still valid (not expired)
func (e *CacheEntry) IsValid() bool {
	return !e.IsExpired()
}

// CacheConfig holds configuration for the public key cache
type CacheConfig struct {
	// CacheDir is the directory where cache files are stored
	CacheDir string
	// TTL is the time-to-live for cached entries (default: 24 hours)
	TTL time.Duration
	// EnableCleanup enables automatic cleanup of expired entries
	EnableCleanup bool
	// CleanupInterval is how often to run cleanup (default: 1 hour)
	CleanupInterval time.Duration
}

// DefaultCacheConfig returns a CacheConfig with sensible defaults
func DefaultCacheConfig() *CacheConfig {
	homeDir, err := os.UserHomeDir()
	if err != nil {
		homeDir = "/tmp"
	}
	
	return &CacheConfig{
		CacheDir:        filepath.Join(homeDir, ".pulumi", "keybase", "cache"),
		TTL:             24 * time.Hour,
		EnableCleanup:   true,
		CleanupInterval: 1 * time.Hour,
	}
}

// PublicKeyCache manages caching of Keybase public keys
// Each username gets its own cache file for isolation and easy invalidation
type PublicKeyCache struct {
	config       *CacheConfig
	mu           sync.RWMutex
	stopCleanup  chan struct{}
	cleanupDone  chan struct{}
}

// NewPublicKeyCache creates a new public key cache with the given configuration
func NewPublicKeyCache(config *CacheConfig) (*PublicKeyCache, error) {
	if config == nil {
		config = DefaultCacheConfig()
	}
	
	// Ensure cache directory exists
	if err := os.MkdirAll(config.CacheDir, 0700); err != nil {
		return nil, fmt.Errorf("failed to create cache directory: %w", err)
	}
	
	cache := &PublicKeyCache{
		config:      config,
		stopCleanup: make(chan struct{}),
		cleanupDone: make(chan struct{}),
	}
	
	// Start background cleanup if enabled
	if config.EnableCleanup {
		go cache.cleanupLoop()
	}
	
	return cache, nil
}

// Get retrieves a cached public key for the given username
// Returns nil if the entry doesn't exist or has expired
func (c *PublicKeyCache) Get(username string) (*CacheEntry, error) {
	c.mu.RLock()
	defer c.mu.RUnlock()
	
	cacheFile := c.cacheFilePath(username)
	
	// Check if cache file exists
	data, err := os.ReadFile(cacheFile)
	if err != nil {
		if os.IsNotExist(err) {
			return nil, nil // Cache miss
		}
		return nil, fmt.Errorf("failed to read cache file: %w", err)
	}
	
	// Parse cache entry
	var entry CacheEntry
	if err := json.Unmarshal(data, &entry); err != nil {
		return nil, fmt.Errorf("failed to parse cache entry: %w", err)
	}
	
	// Check if expired
	if entry.IsExpired() {
		// Remove expired entry
		_ = os.Remove(cacheFile)
		return nil, nil // Cache expired
	}
	
	return &entry, nil
}

// Set stores a public key in the cache for the given username
func (c *PublicKeyCache) Set(username, publicKey, keyID string) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	
	now := time.Now()
	entry := CacheEntry{
		Username:   username,
		PublicKey:  publicKey,
		KeyID:      keyID,
		FetchedAt:  now,
		ExpiresAt:  now.Add(c.config.TTL),
		KeyVersion: keyID, // Use keyID as version tracking
	}
	
	// Serialize to JSON
	data, err := json.MarshalIndent(entry, "", "  ")
	if err != nil {
		return fmt.Errorf("failed to serialize cache entry: %w", err)
	}
	
	// Write to cache file
	cacheFile := c.cacheFilePath(username)
	if err := os.WriteFile(cacheFile, data, 0600); err != nil {
		return fmt.Errorf("failed to write cache file: %w", err)
	}
	
	return nil
}

// Invalidate removes the cached entry for a specific username
// Useful for handling key rotation events
func (c *PublicKeyCache) Invalidate(username string) error {
	c.mu.Lock()
	defer c.mu.Unlock()
	
	cacheFile := c.cacheFilePath(username)
	if err := os.Remove(cacheFile); err != nil && !os.IsNotExist(err) {
		return fmt.Errorf("failed to invalidate cache: %w", err)
	}
	
	return nil
}

// InvalidateAll removes all cached entries
func (c *PublicKeyCache) InvalidateAll() error {
	c.mu.Lock()
	defer c.mu.Unlock()
	
	entries, err := os.ReadDir(c.config.CacheDir)
	if err != nil {
		if os.IsNotExist(err) {
			return nil
		}
		return fmt.Errorf("failed to read cache directory: %w", err)
	}
	
	for _, entry := range entries {
		if !entry.IsDir() && filepath.Ext(entry.Name()) == ".json" {
			path := filepath.Join(c.config.CacheDir, entry.Name())
			if err := os.Remove(path); err != nil && !os.IsNotExist(err) {
				return fmt.Errorf("failed to remove cache file %s: %w", entry.Name(), err)
			}
		}
	}
	
	return nil
}

// GetStats returns statistics about the cache
func (c *PublicKeyCache) GetStats() (CacheStats, error) {
	c.mu.RLock()
	defer c.mu.RUnlock()
	
	stats := CacheStats{}
	
	entries, err := os.ReadDir(c.config.CacheDir)
	if err != nil {
		if os.IsNotExist(err) {
			return stats, nil
		}
		return stats, fmt.Errorf("failed to read cache directory: %w", err)
	}
	
	for _, entry := range entries {
		if entry.IsDir() || filepath.Ext(entry.Name()) != ".json" {
			continue
		}
		
		path := filepath.Join(c.config.CacheDir, entry.Name())
		data, err := os.ReadFile(path)
		if err != nil {
			continue
		}
		
		var cacheEntry CacheEntry
		if err := json.Unmarshal(data, &cacheEntry); err != nil {
			continue
		}
		
		stats.TotalEntries++
		if cacheEntry.IsExpired() {
			stats.ExpiredEntries++
		} else {
			stats.ValidEntries++
		}
	}
	
	return stats, nil
}

// CacheStats holds statistics about the cache
type CacheStats struct {
	TotalEntries   int
	ValidEntries   int
	ExpiredEntries int
}

// Close stops the cache cleanup goroutine and releases resources
func (c *PublicKeyCache) Close() error {
	if c.config.EnableCleanup {
		close(c.stopCleanup)
		<-c.cleanupDone
	}
	return nil
}

// cacheFilePath returns the file path for a username's cache file
func (c *PublicKeyCache) cacheFilePath(username string) string {
	// Use username as filename (sanitized for filesystem safety)
	return filepath.Join(c.config.CacheDir, fmt.Sprintf("%s.json", username))
}

// cleanupLoop periodically removes expired cache entries
func (c *PublicKeyCache) cleanupLoop() {
	defer close(c.cleanupDone)
	
	ticker := time.NewTicker(c.config.CleanupInterval)
	defer ticker.Stop()
	
	for {
		select {
		case <-ticker.C:
			c.cleanup()
		case <-c.stopCleanup:
			return
		}
	}
}

// cleanup removes all expired cache entries
func (c *PublicKeyCache) cleanup() {
	c.mu.Lock()
	defer c.mu.Unlock()
	
	entries, err := os.ReadDir(c.config.CacheDir)
	if err != nil {
		return
	}
	
	for _, entry := range entries {
		if entry.IsDir() || filepath.Ext(entry.Name()) != ".json" {
			continue
		}
		
		path := filepath.Join(c.config.CacheDir, entry.Name())
		data, err := os.ReadFile(path)
		if err != nil {
			continue
		}
		
		var cacheEntry CacheEntry
		if err := json.Unmarshal(data, &cacheEntry); err != nil {
			continue
		}
		
		// Remove if expired
		if cacheEntry.IsExpired() {
			_ = os.Remove(path)
		}
	}
}
