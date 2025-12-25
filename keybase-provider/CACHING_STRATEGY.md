# Public Key Caching Strategy

## Overview

The Keybase provider implements a robust TTL-based caching strategy for public keys to minimize API calls while maintaining security and handling key rotation events. Each Keybase username gets its own cache file for isolation and easy invalidation.

## Architecture

### Design Principles

1. **TTL-Based Expiration**: 24-hour default TTL with configurable duration
2. **Per-User Isolation**: Separate cache file for each username
3. **JSON Format**: Human-readable with metadata timestamps
4. **Automatic Cleanup**: Background goroutine removes expired entries
5. **Thread-Safe**: Concurrent access protected by RW mutex
6. **Key Rotation Support**: Easy invalidation on key change events

### Cache Structure

```
~/.pulumi/keybase/cache/
├── alice.json
├── bob.json
└── charlie.json
```

Each cache file contains:
```json
{
  "username": "alice",
  "public_key": "-----BEGIN PGP PUBLIC KEY BLOCK-----\n...\n-----END PGP PUBLIC KEY BLOCK-----",
  "key_id": "0123456789ABCDEF",
  "fetched_at": "2025-12-25T10:00:00Z",
  "expires_at": "2025-12-26T10:00:00Z",
  "key_version": "0123456789ABCDEF"
}
```

## Components

### 1. CacheEntry

Represents a cached public key with expiration metadata:

- `username`: Keybase username
- `public_key`: Full PGP public key block
- `key_id`: Key identifier for tracking
- `fetched_at`: When the key was fetched from API
- `expires_at`: When the cache entry expires
- `key_version`: For tracking key rotation (uses key_id)

### 2. CacheConfig

Configuration for the cache manager:

- `CacheDir`: Directory for cache files (default: `~/.pulumi/keybase/cache`)
- `TTL`: Time-to-live for entries (default: 24 hours)
- `EnableCleanup`: Enable background cleanup (default: true)
- `CleanupInterval`: Cleanup frequency (default: 1 hour)

### 3. PublicKeyCache

Main cache manager with thread-safe operations:

- `Get(username)`: Retrieve cached public key
- `Set(username, publicKey, keyID)`: Store public key
- `Invalidate(username)`: Remove specific user's cache
- `InvalidateAll()`: Clear entire cache
- `GetStats()`: Get cache statistics
- `Close()`: Cleanup and release resources

## Usage

### Basic Usage

```go
// Create cache with default configuration
cache, err := NewPublicKeyCache(nil)
if err != nil {
    return err
}
defer cache.Close()

// Check cache before API call
entry, err := cache.Get("alice")
if err != nil {
    return err
}

if entry != nil && entry.IsValid() {
    // Use cached public key
    publicKey = entry.PublicKey
} else {
    // Fetch from API
    publicKey, keyID, err := fetchFromKeybaseAPI("alice")
    if err != nil {
        return err
    }
    
    // Store in cache
    err = cache.Set("alice", publicKey, keyID)
    if err != nil {
        // Log error but continue (caching is not critical)
        log.Printf("Failed to cache public key: %v", err)
    }
}
```

### Custom Configuration

```go
config := &CacheConfig{
    CacheDir:        "/custom/path/cache",
    TTL:             12 * time.Hour,  // 12 hours instead of 24
    EnableCleanup:   true,
    CleanupInterval: 30 * time.Minute,
}

cache, err := NewPublicKeyCache(config)
if err != nil {
    return err
}
defer cache.Close()
```

### Handling Key Rotation

When a key rotation event is detected:

```go
// User updated their public key
username := "alice"

// Invalidate old cached key
err := cache.Invalidate(username)
if err != nil {
    log.Printf("Failed to invalidate cache: %v", err)
}

// Fetch new key from API
newPublicKey, newKeyID, err := fetchFromKeybaseAPI(username)
if err != nil {
    return err
}

// Store new key
err = cache.Set(username, newPublicKey, newKeyID)
if err != nil {
    log.Printf("Failed to cache new key: %v", err)
}
```

## Cache Invalidation Strategy

### TTL-Based Invalidation (Primary)

- **Default TTL**: 24 hours
- **Rationale**: Balances freshness with API efficiency
- **Automatic**: Expired entries return nil on Get()
- **Cleanup**: Background goroutine removes expired files

### Event-Based Invalidation (Secondary)

Invalidate cache when:

1. **Key Rotation Detected**
   - User updates their Keybase key
   - Key ID changes
   - Proactive monitoring or error-triggered

2. **Decryption Failure**
   - If decryption fails unexpectedly
   - May indicate key rotation
   - Invalidate and retry with fresh key

3. **User Request**
   - Manual cache clear
   - Administrative operations

4. **API Error Codes**
   - 404 Not Found (user deleted)
   - 410 Gone (key revoked)

## Cache Lifecycle

### 1. Initialization

```
NewPublicKeyCache()
    ↓
Create cache directory
    ↓
Start cleanup goroutine (if enabled)
    ↓
Return cache instance
```

### 2. Get Operation

```
Get(username)
    ↓
Read cache file (username.json)
    ↓
File exists?
    Yes → Parse JSON
        ↓
        Expired?
            Yes → Delete file, return nil
            No  → Return entry
    No  → Return nil
```

### 3. Set Operation

```
Set(username, publicKey, keyID)
    ↓
Create CacheEntry
    - Set fetched_at = now
    - Set expires_at = now + TTL
    - Set key_version = keyID
    ↓
Marshal to JSON
    ↓
Write to file (username.json)
```

### 4. Cleanup Loop

```
Every CleanupInterval:
    ↓
List all cache files
    ↓
For each file:
    ↓
    Read and parse
        ↓
        Expired?
            Yes → Delete file
            No  → Keep file
```

## Performance Characteristics

### Time Complexity

- `Get()`: O(1) - Single file read
- `Set()`: O(1) - Single file write
- `Invalidate()`: O(1) - Single file delete
- `InvalidateAll()`: O(n) - n = number of cached users
- `GetStats()`: O(n) - n = number of cached users
- `Cleanup()`: O(n) - n = number of cached users

### Space Complexity

- Per user: ~2-4 KB (typical PGP key + metadata)
- 100 users: ~200-400 KB
- 1000 users: ~2-4 MB
- Minimal memory footprint

### API Call Reduction

Without cache:
- Encryption for 3 recipients: 3 API calls
- 10 encryptions/day: 30 API calls/day

With cache (24h TTL):
- First encryption: 3 API calls
- Next encryptions: 0 API calls (until expiration)
- Reduction: 90% fewer API calls

## Security Considerations

### File Permissions

- Cache files created with mode `0600` (owner read/write only)
- Cache directory created with mode `0700` (owner full access only)
- Prevents unauthorized access to public keys

### Cache Poisoning

**Risk**: Malicious cache file injection

**Mitigations**:
1. Strict file permissions (0600)
2. JSON parsing validates structure
3. Separate file per user prevents cross-contamination
4. TTL limits impact window

### Key Rotation Window

**Risk**: Using old key during rotation period

**Mitigations**:
1. Decryption failures trigger cache invalidation
2. Short TTL (24h) limits exposure
3. Manual invalidation available
4. Key version tracking (key_id)

### Denial of Service

**Risk**: Excessive cache files

**Mitigations**:
1. Automatic cleanup removes expired entries
2. No unlimited growth
3. Per-user files enable selective cleanup

## Error Handling

### Non-Critical Errors

Cache errors should NOT fail the operation:

```go
entry, err := cache.Get(username)
if err != nil {
    // Log but continue with API fetch
    log.Printf("Cache read error: %v", err)
    entry = nil
}

if entry == nil {
    // Fallback to API
    publicKey, err := fetchFromAPI(username)
    // ...
}
```

### Critical Errors

Only fail on:
- API fetch failures
- Encryption/decryption errors
- Invalid configuration

## Monitoring & Observability

### Cache Statistics

```go
stats, err := cache.GetStats()
if err != nil {
    return err
}

fmt.Printf("Total entries: %d\n", stats.TotalEntries)
fmt.Printf("Valid entries: %d\n", stats.ValidEntries)
fmt.Printf("Expired entries: %d\n", stats.ExpiredEntries)
```

### Metrics to Track

1. **Cache hit rate**: `hits / (hits + misses)`
2. **Expiration rate**: Entries expired per hour
3. **Invalidation events**: Manual/automatic invalidations
4. **API call reduction**: Calls saved vs. no-cache
5. **Cache size**: Disk space used

### Logging

Key events to log:
- Cache initialization
- Cache read errors
- Cache write errors
- Expiration removals
- Manual invalidations
- Cleanup cycles

## Testing

### Test Coverage

- ✅ Cache creation and initialization
- ✅ Set and get operations
- ✅ Expiration handling
- ✅ Invalidation (single and all)
- ✅ Statistics calculation
- ✅ Background cleanup
- ✅ Entry validation
- ✅ Multi-user isolation
- ✅ Concurrent access

### Running Tests

```bash
cd keybase-provider
go test -v
go test -race  # Check for race conditions
go test -cover # Check coverage
```

## Configuration Examples

### Development Environment

```go
// Shorter TTL, frequent cleanup
config := &CacheConfig{
    CacheDir:        "./dev-cache",
    TTL:             1 * time.Hour,
    EnableCleanup:   true,
    CleanupInterval: 5 * time.Minute,
}
```

### Production Environment

```go
// Standard 24h TTL
config := &CacheConfig{
    CacheDir:        "~/.pulumi/keybase/cache",
    TTL:             24 * time.Hour,
    EnableCleanup:   true,
    CleanupInterval: 1 * time.Hour,
}
```

### High-Security Environment

```go
// Shorter TTL for sensitive operations
config := &CacheConfig{
    CacheDir:        "/secure/path/cache",
    TTL:             4 * time.Hour,
    EnableCleanup:   true,
    CleanupInterval: 30 * time.Minute,
}
```

### Disable Caching

```go
// For testing or security requirements
config := &CacheConfig{
    CacheDir:        "/tmp/cache",
    TTL:             0 * time.Second,  // Immediate expiration
    EnableCleanup:   false,
}
```

## Future Enhancements

### Potential Improvements

1. **Encrypted Cache**
   - Encrypt cache files at rest
   - Use system keyring for encryption key

2. **LRU Eviction**
   - Limit total cache size
   - Remove least-recently-used entries

3. **Cache Sharing**
   - System-wide cache for multiple users
   - Proper locking for concurrent processes

4. **Remote Cache**
   - Redis or similar for distributed systems
   - Shared cache across CI/CD runners

5. **Preemptive Refresh**
   - Refresh before expiration
   - Avoid cache miss latency

6. **Cache Compression**
   - Compress large keys
   - Save disk space

## Comparison with Alternatives

### Event-Based Invalidation Only

**Pros**: Always fresh keys
**Cons**: 
- Requires monitoring infrastructure
- More complex implementation
- Still needs fallback logic

**Decision**: Use TTL as primary, events as secondary

### No Caching

**Pros**: Always fresh, simple
**Cons**:
- High API call volume
- Latency on every operation
- Rate limiting risk

**Decision**: Caching provides significant value

### Longer TTL (e.g., 7 days)

**Pros**: Fewer API calls
**Cons**:
- Stale keys longer
- Security risk window
- Harder to debug issues

**Decision**: 24h balances freshness and efficiency

## References

- [Keybase API Documentation](https://keybase.io/docs/api/1.0)
- [Saltpack Specification](https://saltpack.org/)
- [Go Cloud Development Kit](https://gocloud.dev/)
- [Pulumi Secrets Documentation](https://www.pulumi.com/docs/intro/concepts/secrets/)

## Conclusion

The implemented caching strategy provides:

✅ **Efficient**: 90%+ reduction in API calls  
✅ **Secure**: Proper file permissions and key rotation support  
✅ **Reliable**: Thread-safe with comprehensive error handling  
✅ **Maintainable**: Clear code with extensive tests  
✅ **Flexible**: Configurable for different environments  

The 24-hour TTL with per-user isolation strikes the optimal balance between API efficiency and key freshness while supporting event-based invalidation for key rotation scenarios.
