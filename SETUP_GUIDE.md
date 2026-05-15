# 🚀 OASIS — Complete Beginner Setup Guide (Windows)

> **You don't need to know anything about coding to follow this guide.**  
> Just follow each step one by one. Every step is explained in plain English.

---

## 📦 What You Will Be Running

| Part | What it does | Runs on |
|------|-------------|---------|
| **Backend** | The brain — stores your data | http://localhost:8000 |
| **Frontend** | The screen you use | http://localhost:5173 |
| **Ollama** | Free AI assistant (optional but powerful) | http://localhost:11434 |

You need **2 terminal windows** open at the same time (one for backend, one for frontend).

---

## STEP 1 — Download the OASIS Project Files

1. Copy the entire `oasis` folder to somewhere easy to find  
   👉 **Recommended location:** `C:\oasis`

Your folder structure should look like this:
```
C:\oasis\
    backend\
        main.py
        models.py
        schemas.py
        database.py
        requirements.txt
        START_BACKEND.bat    ← you will double-click this
    frontend\
        src\
        package.json
        START_FRONTEND.bat   ← you will double-click this
```

---

## STEP 2 — Open VS Code (Your Code Editor)

1. Click the **Windows Start button** (bottom left of your screen)
2. Type `VS Code` and press **Enter**
3. VS Code will open — it looks like a dark screen with a sidebar on the left

### Open the OASIS Folder in VS Code:
1. In VS Code, click **File** in the top menu bar
2. Click **"Open Folder..."**
3. Navigate to `C:\oasis`
4. Click **"Select Folder"**

✅ You should now see the `backend` and `frontend` folders in the left sidebar of VS Code.

---

## STEP 3 — Open a Terminal Inside VS Code

> A terminal is a text box where you type commands. Think of it like a command center.

1. In VS Code, click **Terminal** in the top menu bar
2. Click **"New Terminal"**
3. A black/dark panel will appear at the **bottom** of VS Code

You will use this to run your commands.

---

## STEP 4 — Start the Backend (The Data Brain)

### Option A — Easy Way (Double-Click):
1. Open **File Explorer** (press `Windows + E`)
2. Go to `C:\oasis\backend`
3. Double-click **`START_BACKEND.bat`**
4. A black window opens — it will install packages and start the server
5. Wait until you see: **`Uvicorn running on http://0.0.0.0:8000`**

### Option B — Using VS Code Terminal:
In the VS Code terminal at the bottom, type these commands one at a time and press **Enter** after each:

```
cd C:\oasis\backend
pip install fastapi uvicorn sqlalchemy pydantic httpx
uvicorn main:app --reload
```

✅ **How to know it worked:** You'll see green text saying `Application startup complete.`

⚠️ **Leave this window open!** If you close it, the backend stops.

---

## STEP 5 — Start the Frontend (The Screen)

1. Open a **second terminal**  
   In VS Code: Click **Terminal → New Terminal** again (you can have multiple)
2. Type these commands one at a time:

```
cd C:\oasis\frontend
npm install
npm run dev
```

✅ **How to know it worked:** You'll see:
```
  ➜  Local:   http://localhost:5173/
```

3. Open your **web browser** (Chrome, Edge, Firefox)
4. Go to: **http://localhost:5173**

🎉 **OASIS is now running!**

---

## STEP 6 — Install Ollama (Free AI — Optional but Recommended)

Ollama lets you use a completely FREE AI on your own computer — no internet required, no API key needed.

### Install Ollama:
1. Go to: **https://ollama.com/download**
2. Click **"Download for Windows"**
3. Run the installer (just keep clicking Next)

### Download a Free AI Model:
1. Open a **new terminal** (in VS Code or press `Windows + R`, type `cmd`, press Enter)
2. Type this and press Enter:
```
ollama pull llama3.2
```
3. Wait for it to download (about 2GB — takes a few minutes)

### Start Ollama:
```
ollama serve
```

✅ Now in OASIS, click **"Show AI Assistant"** button on any gate page to use it!

---

## STEP 7 — Using OASIS (What to Do Next)

1. Open Chrome/Edge and go to **http://localhost:5173**
2. Click **"+ New Use Case"** to create your first AI use case
3. Fill in the details (name, business function, Oracle module)
4. You'll be taken through **6 Gates** — fill in each one
5. After Gate 1, you can see your **Score Report** with charts
6. Use the 🤖 **AI Assistant** button on each gate for guidance

---

## 🔧 Common Problems & Fixes

| Problem | Solution |
|---------|----------|
| `'pip' is not recognized` | Reinstall Python from python.org, check "Add to PATH" |
| `'npm' is not recognized` | Reinstall Node.js from nodejs.org |
| Backend shows error on port 8000 | Another app is using port 8000 — restart your PC |
| White screen at localhost:5173 | Make sure backend is running first |
| AI Assistant says "Ollama not running" | Open terminal and run `ollama serve` |

---

## 🗂️ Daily Usage (Every Time You Open Your Laptop)

Every time you want to use OASIS, you need to start both servers:

1. **Double-click** `C:\oasis\backend\START_BACKEND.bat`
2. **Double-click** `C:\oasis\frontend\START_FRONTEND.bat`
3. Open browser → **http://localhost:5173**

That's it! Your data is saved in a file called `oasis.db` inside the backend folder — it persists forever.

---

## 📁 Where Is My Data Saved?

All your use cases and gate data are stored in:
```
C:\oasis\backend\oasis.db
```
This is a SQLite database file. You can back it up by just copying this file.

---

*Built with FastAPI + React + Ollama · 100% Free · No Cloud Required*
