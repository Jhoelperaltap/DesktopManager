# Remote Desktop Agent

Client-side agent for remote desktop support system.

## Features

- Automatic connection to signalling server
- Screen capture and streaming
- Remote keyboard/mouse control
- System monitoring (CPU, memory, disk)
- Automatic reconnection
- Secure JWT authentication
- Heartbeat mechanism

## Installation

### Windows

\`\`\`bash
# Install Python 3.11+
# Download from python.org

# Install dependencies
pip install -r requirements.txt

# Configure agent
copy .env.example .env
# Edit .env with your settings

# Run agent
python agent.py
\`\`\`

### Linux

\`\`\`bash
# Install Python 3.11+
sudo apt-get install python3.11 python3-pip

# Install system dependencies
sudo apt-get install xvfb x11vnc scrot python3-tk python3-dev

# Install Python dependencies
pip3 install -r requirements.txt

# Configure agent
cp .env.example .env
# Edit .env with your settings

# Run agent
python3 agent.py
\`\`\`

### macOS

\`\`\`bash
# Install Python 3.11+
brew install python@3.11

# Install dependencies
pip3 install -r requirements.txt

# Configure agent
cp .env.example .env
# Edit .env with your settings

# Run agent
python3 agent.py
\`\`\`

## Configuration

Edit `.env` file:

\`\`\`env
AGENT_ID=your-unique-id
AGENT_SECRET=your-secret-key
SIGNALLING_URL=wss://signalling.example.com
BACKEND_URL=https://api.example.com
\`\`\`

## Running as Service

### Windows Service

```powershell
# Install NSSM (Non-Sucking Service Manager)
# Download from nssm.cc

# Install service
nssm install RemoteDesktopAgent "C:\Python311\python.exe" "C:\path\to\agent.py"
nssm set RemoteDesktopAgent AppDirectory "C:\path\to\agent"
nssm start RemoteDesktopAgent
