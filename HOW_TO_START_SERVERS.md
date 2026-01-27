# How to Start Remiro AI Servers

## ⚠️ Common Issue: "localhost refused to connect"

This error appears when the frontend or backend server is not running. Both servers must be running for the application to work.

---

## ✅ Starting Both Servers

### Option 1: Manual Start (Recommended for Development)

#### Step 1: Start Backend Server
Open a terminal and run:
```powershell
cd 'c:\Users\afrin\OneDrive\Desktop\remiro tools new\Remiro\Remiro_AI_Tools-main\backend'
.\start.ps1
```

You should see:
```
Starting FastAPI server...
INFO:     Uvicorn running on http://0.0.0.0:8000
```

**Keep this terminal open!** ⚠️

#### Step 2: Start Frontend Server
Open a **NEW** terminal and run:
```powershell
cd 'c:\Users\afrin\OneDrive\Desktop\remiro tools new\Remiro\Remiro_AI_Tools-main\frontend'
npm run dev
```

You should see:
```
VITE v5.4.21  ready
➜  Local:   http://localhost:3000/
```

**Keep this terminal open too!** ⚠️

---

### Option 2: Quick Start (Both Servers at Once)

Run this command from VS Code terminal:
```powershell
# Start backend (in background)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'c:\Users\afrin\OneDrive\Desktop\remiro tools new\Remiro\Remiro_AI_Tools-main\backend'; .\start.ps1"

# Wait 5 seconds
Start-Sleep -Seconds 5

# Start frontend (in new window)
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'c:\Users\afrin\OneDrive\Desktop\remiro tools new\Remiro\Remiro_AI_Tools-main\frontend'; npm run dev"
```

---

## 🔍 How to Check if Servers are Running

### Check Backend (Port 8000)
```powershell
curl http://localhost:8000/docs
```
If working, you'll see the API documentation.

### Check Frontend (Port 3000)
Open browser to: **http://localhost:3000**

If you see the error "localhost refused to connect", the server is not running.

---

## 🛑 How to Stop Servers

In each terminal window where servers are running, press:
```
Ctrl + C
```

---

## 🔄 Why This Happens

### Common Reasons:
1. **Terminal was closed** - Closing the terminal stops the server
2. **Ctrl+C was pressed** - This stops the server
3. **Computer went to sleep** - May stop the servers
4. **Port already in use** - Another program is using port 3000 or 8000

### Solution:
Always keep both terminal windows open while using the application!

---

## 📋 Quick Checklist

Before accessing the app, verify:

- [ ] Backend terminal is open and showing "Uvicorn running"
- [ ] Frontend terminal is open and showing "VITE ready"
- [ ] You can access http://localhost:8000/docs (backend)
- [ ] You can access http://localhost:3000 (frontend)

---

## 🚨 Troubleshooting

### Error: "Port already in use"

**Backend (Port 8000):**
```powershell
# Find process using port 8000
netstat -ano | findstr :8000
# Kill it (replace PID with the number from above)
taskkill /PID <PID> /F
```

**Frontend (Port 3000):**
```powershell
# Find process using port 3000
netstat -ano | findstr :3000
# Kill it (replace PID with the number from above)
taskkill /PID <PID> /F
```

### Error: "Module not found"

**Backend:**
```powershell
cd 'c:\Users\afrin\OneDrive\Desktop\remiro tools new\Remiro\Remiro_AI_Tools-main\backend'
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Frontend:**
```powershell
cd 'c:\Users\afrin\OneDrive\Desktop\remiro tools new\Remiro\Remiro_AI_Tools-main\frontend'
npm install
```

---

## 💡 Best Practices

1. **Always start backend first** - Frontend needs backend to be ready
2. **Wait 5 seconds** between starting servers
3. **Keep terminals visible** - So you can see if they crash
4. **Don't close terminals** - Servers run in those terminals
5. **Use VS Code integrated terminal** - Easier to manage

---

## ✅ Current Status

**Backend:** http://localhost:8000 ✅  
**Frontend:** http://localhost:3000 ✅  

Both servers are now running!

You can now:
- Access the app at http://localhost:3000
- Use the Career Path Generator
- Test all other tools

**Remember:** Keep both terminal windows open!
