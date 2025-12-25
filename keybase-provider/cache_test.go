package keybase

import (
	"os"
	"path/filepath"
	"testing"
	"time"
)

func TestNewPublicKeyCache(t *testing.T) {
	tmpDir := t.TempDir()
	
	config := &CacheConfig{
		CacheDir:        tmpDir,
		TTL:             24 * time.Hour,
		EnableCleanup:   false,
		CleanupInterval: 1 * time.Hour,
	}
	
	cache, err := NewPublicKeyCache(config)
	if err != nil {
		t.Fatalf("Failed to create cache: %v", err)
	}
	defer cache.Close()
	
	// Verify cache directory was created
	if _, err := os.Stat(tmpDir); os.IsNotExist(err) {
		t.Error("Cache directory was not created")
	}
}

func TestCacheSetAndGet(t *testing.T) {
	tmpDir := t.TempDir()
	
	config := &CacheConfig{
		CacheDir:        tmpDir,
		TTL:             24 * time.Hour,
		EnableCleanup:   false,
		CleanupInterval: 1 * time.Hour,
	}
	
	cache, err := NewPublicKeyCache(config)
	if err != nil {
		t.Fatalf("Failed to create cache: %v", err)
	}
	defer cache.Close()
	
	// Test Set
	username := "alice"
	publicKey := "-----BEGIN PGP PUBLIC KEY BLOCK-----\ntest_key_data\n-----END PGP PUBLIC KEY BLOCK-----"
	keyID := "0123456789ABCDEF"
	
	err = cache.Set(username, publicKey, keyID)
	if err != nil {
		t.Fatalf("Failed to set cache entry: %v", err)
	}
	
	// Test Get
	entry, err := cache.Get(username)
	if err != nil {
		t.Fatalf("Failed to get cache entry: %v", err)
	}
	
	if entry == nil {
		t.Fatal("Expected cache entry, got nil")
	}
	
	if entry.Username != username {
		t.Errorf("Expected username %s, got %s", username, entry.Username)
	}
	
	if entry.PublicKey != publicKey {
		t.Errorf("Expected public key %s, got %s", publicKey, entry.PublicKey)
	}
	
	if entry.KeyID != keyID {
		t.Errorf("Expected key ID %s, got %s", keyID, entry.KeyID)
	}
	
	if entry.IsExpired() {
		t.Error("Entry should not be expired")
	}
	
	// Verify the cache file exists
	cacheFile := filepath.Join(tmpDir, username+".json")
	if _, err := os.Stat(cacheFile); os.IsNotExist(err) {
		t.Error("Cache file was not created")
	}
}

func TestCacheGetNonExistent(t *testing.T) {
	tmpDir := t.TempDir()
	
	config := &CacheConfig{
		CacheDir:        tmpDir,
		TTL:             24 * time.Hour,
		EnableCleanup:   false,
		CleanupInterval: 1 * time.Hour,
	}
	
	cache, err := NewPublicKeyCache(config)
	if err != nil {
		t.Fatalf("Failed to create cache: %v", err)
	}
	defer cache.Close()
	
	entry, err := cache.Get("nonexistent")
	if err != nil {
		t.Fatalf("Get should not return error for non-existent entry: %v", err)
	}
	
	if entry != nil {
		t.Error("Expected nil for non-existent entry")
	}
}

func TestCacheExpiration(t *testing.T) {
	tmpDir := t.TempDir()
	
	// Use a very short TTL for testing
	config := &CacheConfig{
		CacheDir:        tmpDir,
		TTL:             100 * time.Millisecond,
		EnableCleanup:   false,
		CleanupInterval: 1 * time.Hour,
	}
	
	cache, err := NewPublicKeyCache(config)
	if err != nil {
		t.Fatalf("Failed to create cache: %v", err)
	}
	defer cache.Close()
	
	username := "bob"
	publicKey := "test_public_key"
	keyID := "test_key_id"
	
	// Set cache entry
	err = cache.Set(username, publicKey, keyID)
	if err != nil {
		t.Fatalf("Failed to set cache entry: %v", err)
	}
	
	// Immediately retrieve - should be valid
	entry, err := cache.Get(username)
	if err != nil {
		t.Fatalf("Failed to get cache entry: %v", err)
	}
	if entry == nil {
		t.Fatal("Expected valid cache entry")
	}
	
	// Wait for expiration
	time.Sleep(150 * time.Millisecond)
	
	// Retrieve again - should be expired and return nil
	entry, err = cache.Get(username)
	if err != nil {
		t.Fatalf("Get should not return error for expired entry: %v", err)
	}
	if entry != nil {
		t.Error("Expected nil for expired entry")
	}
	
	// Cache file should be removed
	cacheFile := filepath.Join(tmpDir, username+".json")
	if _, err := os.Stat(cacheFile); !os.IsNotExist(err) {
		t.Error("Expired cache file should be removed")
	}
}

func TestCacheInvalidate(t *testing.T) {
	tmpDir := t.TempDir()
	
	config := &CacheConfig{
		CacheDir:        tmpDir,
		TTL:             24 * time.Hour,
		EnableCleanup:   false,
		CleanupInterval: 1 * time.Hour,
	}
	
	cache, err := NewPublicKeyCache(config)
	if err != nil {
		t.Fatalf("Failed to create cache: %v", err)
	}
	defer cache.Close()
	
	username := "charlie"
	publicKey := "test_public_key"
	keyID := "test_key_id"
	
	// Set cache entry
	err = cache.Set(username, publicKey, keyID)
	if err != nil {
		t.Fatalf("Failed to set cache entry: %v", err)
	}
	
	// Verify it exists
	entry, err := cache.Get(username)
	if err != nil {
		t.Fatalf("Failed to get cache entry: %v", err)
	}
	if entry == nil {
		t.Fatal("Expected cache entry")
	}
	
	// Invalidate
	err = cache.Invalidate(username)
	if err != nil {
		t.Fatalf("Failed to invalidate cache: %v", err)
	}
	
	// Verify it's gone
	entry, err = cache.Get(username)
	if err != nil {
		t.Fatalf("Get should not return error after invalidation: %v", err)
	}
	if entry != nil {
		t.Error("Expected nil after invalidation")
	}
}

func TestCacheInvalidateAll(t *testing.T) {
	tmpDir := t.TempDir()
	
	config := &CacheConfig{
		CacheDir:        tmpDir,
		TTL:             24 * time.Hour,
		EnableCleanup:   false,
		CleanupInterval: 1 * time.Hour,
	}
	
	cache, err := NewPublicKeyCache(config)
	if err != nil {
		t.Fatalf("Failed to create cache: %v", err)
	}
	defer cache.Close()
	
	// Set multiple cache entries
	users := []string{"alice", "bob", "charlie"}
	for _, username := range users {
		err = cache.Set(username, "public_key_"+username, "key_id_"+username)
		if err != nil {
			t.Fatalf("Failed to set cache entry for %s: %v", username, err)
		}
	}
	
	// Verify all exist
	for _, username := range users {
		entry, err := cache.Get(username)
		if err != nil {
			t.Fatalf("Failed to get cache entry for %s: %v", username, err)
		}
		if entry == nil {
			t.Fatalf("Expected cache entry for %s", username)
		}
	}
	
	// Invalidate all
	err = cache.InvalidateAll()
	if err != nil {
		t.Fatalf("Failed to invalidate all: %v", err)
	}
	
	// Verify all are gone
	for _, username := range users {
		entry, err := cache.Get(username)
		if err != nil {
			t.Fatalf("Get should not return error for %s: %v", username, err)
		}
		if entry != nil {
			t.Errorf("Expected nil for %s after invalidate all", username)
		}
	}
}

func TestCacheStats(t *testing.T) {
	tmpDir := t.TempDir()
	
	config := &CacheConfig{
		CacheDir:        tmpDir,
		TTL:             100 * time.Millisecond,
		EnableCleanup:   false,
		CleanupInterval: 1 * time.Hour,
	}
	
	cache, err := NewPublicKeyCache(config)
	if err != nil {
		t.Fatalf("Failed to create cache: %v", err)
	}
	defer cache.Close()
	
	// Add some entries
	err = cache.Set("alice", "key1", "id1")
	if err != nil {
		t.Fatalf("Failed to set cache entry: %v", err)
	}
	
	err = cache.Set("bob", "key2", "id2")
	if err != nil {
		t.Fatalf("Failed to set cache entry: %v", err)
	}
	
	// Get stats immediately - both should be valid
	stats, err := cache.GetStats()
	if err != nil {
		t.Fatalf("Failed to get stats: %v", err)
	}
	
	if stats.TotalEntries != 2 {
		t.Errorf("Expected 2 total entries, got %d", stats.TotalEntries)
	}
	
	if stats.ValidEntries != 2 {
		t.Errorf("Expected 2 valid entries, got %d", stats.ValidEntries)
	}
	
	if stats.ExpiredEntries != 0 {
		t.Errorf("Expected 0 expired entries, got %d", stats.ExpiredEntries)
	}
	
	// Wait for expiration
	time.Sleep(150 * time.Millisecond)
	
	// Get stats after expiration
	stats, err = cache.GetStats()
	if err != nil {
		t.Fatalf("Failed to get stats: %v", err)
	}
	
	if stats.TotalEntries != 2 {
		t.Errorf("Expected 2 total entries, got %d", stats.TotalEntries)
	}
	
	if stats.ExpiredEntries != 2 {
		t.Errorf("Expected 2 expired entries, got %d", stats.ExpiredEntries)
	}
	
	if stats.ValidEntries != 0 {
		t.Errorf("Expected 0 valid entries, got %d", stats.ValidEntries)
	}
}

func TestCacheCleanup(t *testing.T) {
	tmpDir := t.TempDir()
	
	config := &CacheConfig{
		CacheDir:        tmpDir,
		TTL:             100 * time.Millisecond,
		EnableCleanup:   true,
		CleanupInterval: 200 * time.Millisecond,
	}
	
	cache, err := NewPublicKeyCache(config)
	if err != nil {
		t.Fatalf("Failed to create cache: %v", err)
	}
	defer cache.Close()
	
	// Add entries
	err = cache.Set("alice", "key1", "id1")
	if err != nil {
		t.Fatalf("Failed to set cache entry: %v", err)
	}
	
	err = cache.Set("bob", "key2", "id2")
	if err != nil {
		t.Fatalf("Failed to set cache entry: %v", err)
	}
	
	// Wait for expiration
	time.Sleep(150 * time.Millisecond)
	
	// Wait for cleanup to run
	time.Sleep(300 * time.Millisecond)
	
	// Check that files were removed
	entries, err := os.ReadDir(tmpDir)
	if err != nil {
		t.Fatalf("Failed to read cache directory: %v", err)
	}
	
	jsonFiles := 0
	for _, entry := range entries {
		if !entry.IsDir() && filepath.Ext(entry.Name()) == ".json" {
			jsonFiles++
		}
	}
	
	if jsonFiles != 0 {
		t.Errorf("Expected 0 cache files after cleanup, got %d", jsonFiles)
	}
}

func TestCacheEntryIsExpired(t *testing.T) {
	now := time.Now()
	
	tests := []struct {
		name      string
		expiresAt time.Time
		want      bool
	}{
		{
			name:      "not expired",
			expiresAt: now.Add(1 * time.Hour),
			want:      false,
		},
		{
			name:      "expired",
			expiresAt: now.Add(-1 * time.Hour),
			want:      true,
		},
		{
			name:      "just expired",
			expiresAt: now.Add(-1 * time.Millisecond),
			want:      true,
		},
	}
	
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			entry := &CacheEntry{
				ExpiresAt: tt.expiresAt,
			}
			
			if got := entry.IsExpired(); got != tt.want {
				t.Errorf("IsExpired() = %v, want %v", got, tt.want)
			}
		})
	}
}

func TestCacheEntryIsValid(t *testing.T) {
	now := time.Now()
	
	tests := []struct {
		name      string
		expiresAt time.Time
		want      bool
	}{
		{
			name:      "valid",
			expiresAt: now.Add(1 * time.Hour),
			want:      true,
		},
		{
			name:      "invalid",
			expiresAt: now.Add(-1 * time.Hour),
			want:      false,
		},
	}
	
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			entry := &CacheEntry{
				ExpiresAt: tt.expiresAt,
			}
			
			if got := entry.IsValid(); got != tt.want {
				t.Errorf("IsValid() = %v, want %v", got, tt.want)
			}
		})
	}
}

func TestDefaultCacheConfig(t *testing.T) {
	config := DefaultCacheConfig()
	
	if config.TTL != 24*time.Hour {
		t.Errorf("Expected TTL of 24 hours, got %v", config.TTL)
	}
	
	if !config.EnableCleanup {
		t.Error("Expected cleanup to be enabled by default")
	}
	
	if config.CleanupInterval != 1*time.Hour {
		t.Errorf("Expected cleanup interval of 1 hour, got %v", config.CleanupInterval)
	}
	
	if config.CacheDir == "" {
		t.Error("Expected non-empty cache directory")
	}
}

func TestMultipleUsersIsolation(t *testing.T) {
	tmpDir := t.TempDir()
	
	config := &CacheConfig{
		CacheDir:        tmpDir,
		TTL:             24 * time.Hour,
		EnableCleanup:   false,
		CleanupInterval: 1 * time.Hour,
	}
	
	cache, err := NewPublicKeyCache(config)
	if err != nil {
		t.Fatalf("Failed to create cache: %v", err)
	}
	defer cache.Close()
	
	// Set entries for multiple users
	users := map[string]struct {
		publicKey string
		keyID     string
	}{
		"alice":   {"alice_public_key", "alice_key_id"},
		"bob":     {"bob_public_key", "bob_key_id"},
		"charlie": {"charlie_public_key", "charlie_key_id"},
	}
	
	for username, data := range users {
		err = cache.Set(username, data.publicKey, data.keyID)
		if err != nil {
			t.Fatalf("Failed to set cache entry for %s: %v", username, err)
		}
	}
	
	// Verify each user has their own isolated cache
	for username, expected := range users {
		entry, err := cache.Get(username)
		if err != nil {
			t.Fatalf("Failed to get cache entry for %s: %v", username, err)
		}
		
		if entry == nil {
			t.Fatalf("Expected cache entry for %s", username)
		}
		
		if entry.PublicKey != expected.publicKey {
			t.Errorf("User %s: expected public key %s, got %s", username, expected.publicKey, entry.PublicKey)
		}
		
		if entry.KeyID != expected.keyID {
			t.Errorf("User %s: expected key ID %s, got %s", username, expected.keyID, entry.KeyID)
		}
		
		// Verify separate file exists
		cacheFile := filepath.Join(tmpDir, username+".json")
		if _, err := os.Stat(cacheFile); os.IsNotExist(err) {
			t.Errorf("Cache file for %s was not created", username)
		}
	}
}
