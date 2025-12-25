package keybase_test

import (
	"fmt"
	"log"
	"time"

	"github.com/pulumi/pulumi-keybase"
)

// Example demonstrates basic cache usage
func Example() {
	// Use isolated temp directory for predictable output
	config := &keybase.CacheConfig{
		CacheDir:        "/tmp/example-basic",
		TTL:             24 * time.Hour,
		EnableCleanup:   false,
		CleanupInterval: 1 * time.Hour,
	}
	
	cache, err := keybase.NewPublicKeyCache(config)
	if err != nil {
		log.Fatal(err)
	}
	defer cache.Close()
	
	// Clean up first to ensure predictable output
	cache.InvalidateAll()

	// Try to get cached public key
	username := "alice"
	entry, err := cache.Get(username)
	if err != nil {
		log.Fatal(err)
	}

	if entry != nil && entry.IsValid() {
		fmt.Printf("Cache hit for user: %s\n", username)
		// Use cached public key
		_ = entry.PublicKey
	} else {
		fmt.Printf("Cache miss for user: %s\n", username)
		// Would fetch from API here
		// publicKey, keyID := fetchFromKeybaseAPI(username)
		// cache.Set(username, publicKey, keyID)
	}

	// Output: Cache miss for user: alice
}

// Example_customConfiguration shows how to use custom cache configuration
func Example_customConfiguration() {
	config := &keybase.CacheConfig{
		CacheDir:        "/tmp/keybase-cache",
		TTL:             12 * time.Hour, // 12 hours instead of 24
		EnableCleanup:   true,
		CleanupInterval: 30 * time.Minute,
	}

	cache, err := keybase.NewPublicKeyCache(config)
	if err != nil {
		log.Fatal(err)
	}
	defer cache.Close()

	fmt.Println("Cache created with custom configuration")
	// Output: Cache created with custom configuration
}

// Example_keyRotation demonstrates handling key rotation events
func Example_keyRotation() {
	cache, err := keybase.NewPublicKeyCache(nil)
	if err != nil {
		log.Fatal(err)
	}
	defer cache.Close()

	username := "bob"

	// Store initial key
	err = cache.Set(username, "old_public_key", "old_key_id")
	if err != nil {
		log.Fatal(err)
	}

	// Simulate key rotation event
	fmt.Printf("Key rotation detected for %s\n", username)

	// Invalidate old key
	err = cache.Invalidate(username)
	if err != nil {
		log.Printf("Failed to invalidate cache: %v", err)
	}

	// Store new key
	err = cache.Set(username, "new_public_key", "new_key_id")
	if err != nil {
		log.Fatal(err)
	}

	fmt.Println("Cache updated with new key")

	// Output:
	// Key rotation detected for bob
	// Cache updated with new key
}

// Example_statistics demonstrates cache statistics
func Example_statistics() {
	cache, err := keybase.NewPublicKeyCache(nil)
	if err != nil {
		log.Fatal(err)
	}
	defer cache.Close()

	// Add some entries
	cache.Set("alice", "key1", "id1")
	cache.Set("bob", "key2", "id2")
	cache.Set("charlie", "key3", "id3")

	// Get statistics
	stats, err := cache.GetStats()
	if err != nil {
		log.Fatal(err)
	}

	fmt.Printf("Total entries: %d\n", stats.TotalEntries)
	fmt.Printf("Valid entries: %d\n", stats.ValidEntries)
	fmt.Printf("Expired entries: %d\n", stats.ExpiredEntries)

	// Output:
	// Total entries: 3
	// Valid entries: 3
	// Expired entries: 0
}

// Example_multipleUsers demonstrates per-user cache isolation
func Example_multipleUsers() {
	cache, err := keybase.NewPublicKeyCache(nil)
	if err != nil {
		log.Fatal(err)
	}
	defer cache.Close()

	// Store keys for multiple users
	users := []string{"alice", "bob", "charlie"}
	for _, username := range users {
		publicKey := fmt.Sprintf("public_key_for_%s", username)
		keyID := fmt.Sprintf("key_id_for_%s", username)
		err := cache.Set(username, publicKey, keyID)
		if err != nil {
			log.Fatal(err)
		}
	}

	// Each user has isolated cache
	for _, username := range users {
		entry, err := cache.Get(username)
		if err != nil {
			log.Fatal(err)
		}
		if entry != nil {
			fmt.Printf("Cached key found for: %s\n", username)
		}
	}

	// Output:
	// Cached key found for: alice
	// Cached key found for: bob
	// Cached key found for: charlie
}

// Example_invalidateAll demonstrates clearing entire cache
func Example_invalidateAll() {
	// Use temp directory to ensure isolation
	config := &keybase.CacheConfig{
		CacheDir:        "/tmp/example-invalidate-all",
		TTL:             24 * time.Hour,
		EnableCleanup:   false,
		CleanupInterval: 1 * time.Hour,
	}
	
	cache, err := keybase.NewPublicKeyCache(config)
	if err != nil {
		log.Fatal(err)
	}
	defer cache.Close()
	
	// Clean up first
	cache.InvalidateAll()

	// Add multiple entries
	cache.Set("alice", "key1", "id1")
	cache.Set("bob", "key2", "id2")

	stats, _ := cache.GetStats()
	fmt.Printf("Before: %d entries\n", stats.TotalEntries)

	// Clear all cache
	err = cache.InvalidateAll()
	if err != nil {
		log.Fatal(err)
	}

	stats, _ = cache.GetStats()
	fmt.Printf("After: %d entries\n", stats.TotalEntries)

	// Output:
	// Before: 2 entries
	// After: 0 entries
}

// Example_gracefulDegradation shows cache errors don't block operations
func Example_gracefulDegradation() {
	// Use isolated temp directory
	config := &keybase.CacheConfig{
		CacheDir:        "/tmp/example-graceful",
		TTL:             24 * time.Hour,
		EnableCleanup:   false,
		CleanupInterval: 1 * time.Hour,
	}
	
	cache, err := keybase.NewPublicKeyCache(config)
	if err != nil {
		log.Fatal(err)
	}
	defer cache.Close()
	
	// Clean up first
	cache.InvalidateAll()

	username := "alice"

	// Try to get from cache
	entry, err := cache.Get(username)
	if err != nil {
		// Don't fail on cache errors
		entry = nil
	}

	if entry == nil {
		// Fallback to API
		fmt.Printf("Fetching %s from API (cache miss or error)\n", username)
		// publicKey, keyID := fetchFromKeybaseAPI(username)
		// Use publicKey...
	}

	// Output: Fetching alice from API (cache miss or error)
}

// Example_defaultConfig demonstrates default configuration values
func Example_defaultConfig() {
	config := keybase.DefaultCacheConfig()

	fmt.Printf("TTL: %v\n", config.TTL)
	fmt.Printf("Cleanup enabled: %v\n", config.EnableCleanup)
	fmt.Printf("Cleanup interval: %v\n", config.CleanupInterval)

	// Output:
	// TTL: 24h0m0s
	// Cleanup enabled: true
	// Cleanup interval: 1h0m0s
}

// Example_expiredEntry shows how expired entries are handled
func Example_expiredEntry() {
	// Create cache with very short TTL for testing
	config := &keybase.CacheConfig{
		CacheDir:        "/tmp/test-cache",
		TTL:             1 * time.Nanosecond, // Expires immediately
		EnableCleanup:   false,
		CleanupInterval: 1 * time.Hour,
	}

	cache, err := keybase.NewPublicKeyCache(config)
	if err != nil {
		log.Fatal(err)
	}
	defer cache.Close()

	username := "alice"

	// Store key
	cache.Set(username, "public_key", "key_id")

	// Try to get it - will be expired
	time.Sleep(2 * time.Millisecond)
	entry, err := cache.Get(username)
	if err != nil {
		log.Fatal(err)
	}

	if entry == nil {
		fmt.Println("Entry expired and removed from cache")
	}

	// Output: Entry expired and removed from cache
}
