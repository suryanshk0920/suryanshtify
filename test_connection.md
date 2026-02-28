# Testing Android Device Connection

## Issue
Physical Android device can't connect to backend at `http://10.78.24.238:8000`

## Steps to Fix

### 1. Allow Port 8000 Through Windows Firewall

**Option A: Using Windows Defender Firewall GUI**
1. Open Windows Defender Firewall with Advanced Security
2. Click "Inbound Rules" → "New Rule"
3. Select "Port" → Next
4. Select "TCP" and enter port "8000" → Next
5. Select "Allow the connection" → Next
6. Check all profiles (Domain, Private, Public) → Next
7. Name it "FastAPI Music Backend" → Finish

**Option B: Using PowerShell (Run as Administrator)**
```powershell
netsh advfirewall firewall add rule name="FastAPI Music Backend" dir=in action=allow protocol=TCP localport=8000
```

### 2. Verify Backend is Listening on All Interfaces

Check that backend is running on `0.0.0.0:8000` (not `127.0.0.1:8000`)

In backend logs, you should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### 3. Test Connection from Phone

Open browser on your Android phone and navigate to:
```
http://10.78.24.238:8000/health
```

You should see:
```json
{"status":"healthy"}
```

### 4. Verify Same WiFi Network

- Computer and phone must be on the same WiFi network
- Some corporate/public WiFi networks block device-to-device communication

### 5. Alternative: Use ngrok (if firewall doesn't work)

If firewall rules don't work, use ngrok to create a public tunnel:

```bash
# Install ngrok from https://ngrok.com/
ngrok http 8000
```

Then update `app_config.dart` with the ngrok URL:
```dart
return 'https://your-ngrok-url.ngrok.io';
```

## Current Configuration

- Computer IP: `10.78.24.238`
- Backend Port: `8000`
- Flutter Config: `http://10.78.24.238:8000`
