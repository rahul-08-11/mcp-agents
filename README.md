# AGENT CHATTING SYSTEM POWERED BY MCP AND AZURE OPENAI



A modern MCP (Model Context Protocol) agent platform that allows users to create, configure, and chat with AI agents powered by various MCP tools.

## DEMO VIDEOS
[mcpstudio.webm](https://github.com/user-attachments/assets/f4ee72d5-04dd-4315-b12d-3ec9e770b95c)

## CREATE INSTA POST VIA MCP CHAT AGENT
[ezgif-5096a0075bd78c.webm](https://github.com/user-attachments/assets/78c6b25c-fe3a-4ac6-a0d0-9954a4f90333)


## 🚀 Features

### Backend (FastAPI + Clean Architecture)
- **User Authentication**: JWT-based authentication with secure password hashing
- **Agent Management**: Create, configure, and manage AI agents with custom system prompts
- **MCP Tool Integration**: Connect and manage MCP (Model Context Protocol) tools
- **Chat System**: Real-time communication with AI agents using LangChain/LangGraph
- **Clean Architecture**: Separation of concerns with entities, use cases, and infrastructure layers
- **Database**: PostgreSQL with SQLAlchemy and Alembic migrations

### Frontend (React + TypeScript + Tailwind CSS)
- **Modern UI**: Beautiful, responsive interface built with Tailwind CSS
- **Authentication**: Secure login/signup with JWT token management
- **Agent Dashboard**: Intuitive interface for managing AI agents
- **Tool Configuration**: Easy setup and management of MCP tool connections
- **Chat Interface**: Real-time chat with AI agents
- **Responsive Design**: Works seamlessly on desktop and mobile devices

### Supported MCP Tools
- **WooCommerce**: E-commerce store management
- **Instagram**: Social media automation
- **Media Engine**: AI-powered media processing
- **Web Search**: Real-time web search capabilities
- **Weather**: Current weather information

## 🏗️ Architecture

### Backend Structure
```
backend/
├── app/
│   ├── core/
│   │   ├── entities/          # Domain entities (User, Agent, Tool)
│   │   ├── interfaces/        # Repository interfaces
│   │   └── exceptions/        # Custom exceptions
│   ├── application/
│   │   └── use_cases/         # Business logic
│   ├── infrastructure/
│   │   ├── ai/                # LangChain/LangGraph integration
│   │   ├── auth/              # JWT and password services
│   │   ├── database/          # SQLAlchemy models and repositories
│   │   └── external/          # MCP client integration
│   └── presentation/
│       ├── api/               # FastAPI endpoints
│       ├── schemas/           # Pydantic models
│       └── middleware/        # Authentication middleware
```

### Frontend Structure
```
frontend/
├── src/
│   ├── components/            # Reusable UI components
│   ├── pages/                 # Route-based pages
│   ├── context/               # React contexts (Auth)
│   ├── lib/                   # API client and utilities
│   ├── types/                 # TypeScript interfaces
│   └── styles/                # Tailwind CSS styling
```

## 🛠️ Setup & Installation

### Prerequisites
- Python 3.12+
- Node.js 16+
- PostgreSQL
- npm or yarn

### Backend Setup

1. **Navigate to backend directory:**
```bash
cd backend
```

2. **Create and activate virtual environment:**
```bash
python -m venv backend-venv
source backend-venv/bin/activate  # On Windows: backend-venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables:**
Create a `.env` file in the backend directory:
```env
DATABASE_URL=postgresql://user:password@localhost/aistudio
ASYNC_DATABASE_URL=postgresql+asyncpg://user:password@localhost/aistudio
AGENT_MEMORY_DATABASE_URI=postgresql+asyncpg://user:password@localhost/aistudio

# JWT Configuration
SECRET_KEY=your_secret_key_here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Azure OpenAI Configuration
AZURE_OPENAI_ENDPOINT=your_azure_openai_endpoint
AZURE_OPENAI_API_KEY=your_azure_openai_api_key
AZURE_OPENAI_DEPLOYMENT=your_deployment_name
AZURE_OPENAI_MODEL=gpt-4
AZURE_OPENAI_API_VERSION=2024-02-01

# Optional: External services
SEARX_HOST=http://localhost:8888
OPENWEATHERMAP_API_KEY=your_weather_api_key
ENCRYPTION_KEY=your_encryption_key_here
```

5. **Run database migrations:**
```bash
alembic upgrade head
```

6. **Start the backend server:**
```bash
python -m app.main
```

### Frontend Setup

1. **Navigate to frontend directory:**
```bash
cd frontend
```

2. **Install dependencies:**
```bash
npm install
```

3. **Set up environment variables:**
Create a `.env.development` file:
```env
REACT_APP_API_URL=http://localhost:8000
```

4. **Start the frontend server:**
```bash
npm start
```

## 📱 Usage

1. **Access the application** at `http://localhost:3000`
2. **Sign up** for a new account or **log in** with existing credentials
3. **Navigate to MCP Tools** to connect your external services
4. **Create AI Agents** and configure them with your connected tools
5. **Start chatting** with your AI agents!

## 🔧 API Endpoints

### Authentication
- `POST /api/v1/users/signup` - Create new user account
- `POST /api/v1/users/login` - User login
- `GET /api/v1/users/me` - Get current user profile

### Agents
- `GET /api/v1/agents/` - List user's agents
- `POST /api/v1/agents/` - Create new agent
- `GET /api/v1/agents/{id}` - Get agent details
- `PUT /api/v1/agents/{id}` - Update agent
- `DELETE /api/v1/agents/{id}` - Delete agent
- `POST /api/v1/agents/{id}/chat` - Chat with agent

### MCP Tools
- `GET /api/v1/tools/available` - List available MCP tools
- `GET /api/v1/tools/` - List user's connected tools
- `POST /api/v1/tools/` - Connect new tool
- `PUT /api/v1/tools/{id}` - Update tool connection
- `DELETE /api/v1/tools/{id}` - Remove tool connection

## 🧪 Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 🚀 Deployment

### Backend Deployment
- Use Docker or deploy to cloud platforms like AWS, Google Cloud, or Azure
- Set up PostgreSQL database in production
- Configure environment variables for production

### Frontend Deployment
- Build the production bundle: `npm run build`
- Deploy to services like Netlify, Vercel, or AWS S3

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support, please open an issue in the GitHub repository or contact the development team.

---

Built with ❤️ using FastAPI, React, and modern web technologies. 
