# Migration from WebSocket to Polling

## Changes Made for AWS App Runner Compatibility

AWS App Runner doesn't support WebSocket connections, so the real-time leaderboard has been updated to use HTTP polling instead.

## What Changed

### 1. Leaderboard Endpoint (`app/routes/leaderboard.py`)

**Before**: WebSocket endpoint at `WS /api/leaderboard/live`
```python
@router.websocket("/live")
async def websocket_leaderboard(websocket: WebSocket):
    # WebSocket connection with 3-second push intervals
```

**After**: HTTP polling endpoint at `GET /api/leaderboard/live`
```python
@router.get("/live")
async def get_live_leaderboard(limit: int = 50, db: AsyncSession = Depends(get_db)):
    # Returns same data structure, client polls every 3 seconds
```

### 2. Removed Dependencies

**From `requirements.txt`**:
- ❌ `websockets==13.0` (removed)

**From `app/routes/leaderboard.py`**:
- ❌ `WebSocket`, `WebSocketDisconnect` imports
- ❌ `active_connections` list
- ❌ `broadcast_leaderboard_update()` function

### 3. Admin Announcements (`app/routes/admin.py`)

**Before**: Broadcast to active WebSocket connections
```python
@router.post("/broadcast")
async def broadcast_message(message: str): 
    # Send to active WebSocket connections
```

**After**: Simple endpoint (announcements can be stored in DB if needed)
```python
@router.get("/announcements")
async def get_announcements():
    # Return stored announcements or placeholder
```

### 4. Frontend Integration

**Environment Variables**:
- ❌ Removed `VITE_WS_URL=ws://localhost:5000`
- ✅ Use `VITE_API_URL=http://localhost:5000/api` only

**Polling Implementation** (for frontend):
```javascript
// Poll leaderboard every 3 seconds
useEffect(() => {
  const fetchLeaderboard = async () => {
    const response = await axios.get('/api/leaderboard/live');
    setLeaderboard(response.data);
  };
  
  fetchLeaderboard(); // Initial load
  const interval = setInterval(fetchLeaderboard, 3000); // Poll every 3s
  
  return () => clearInterval(interval); // Cleanup
}, []);
```

## Benefits of Polling Approach

✅ **App Runner Compatible**: No WebSocket support needed
✅ **Simpler Infrastructure**: Standard HTTP only
✅ **Better Error Handling**: Failed requests don't require reconnection logic
✅ **Easier Debugging**: Standard HTTP logs
✅ **CDN Cacheable**: Can add short-lived caching if needed

## Performance Considerations

- **Polling Interval**: 3 seconds (configurable)
- **Request Size**: ~5-10KB for 50 teams
- **Concurrent Users**: 100 teams polling = ~33 requests/second (manageable)
- **Database Load**: Same as WebSocket (one query per update cycle)

## Response Format

The `/api/leaderboard/live` endpoint returns:

```json
{
  "type": "leaderboard_update",
  "entries": [
    {
      "rank": 1,
      "team_id": "uuid",
      "team_name": "Team A",
      "total_score": 30,
      "task1_score": 10,
      "task2_score": 10,
      "task3_score": 10,
      "task1_completed": true,
      "task2_completed": true,
      "task3_completed": true,
      "is_top_three": true
    }
  ],
  "total_teams": 25,
  "timestamp": "2026-02-14T10:30:00.000Z"
}
```

## Testing

Test the polling endpoint:

```bash
# Single request
curl http://localhost:5000/api/leaderboard/live

# Watch updates (using watch command)
watch -n 3 curl -s http://localhost:5000/api/leaderboard/live | jq
```

## Deployment Notes

- No special WebSocket configuration needed in App Runner
- Standard HTTP/HTTPS health checks work normally
- Load balancer configuration is simpler
- Auto-scaling based on HTTP request metrics
