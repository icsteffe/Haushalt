# Typical setup:
- Terminal 1: Backend – cd backend && uvicorn app.main:app --reload (already running)
- Terminal 2: Frontend – cd frontend && npm run dev

The app will be available at http://localhost:5173 with the API at http://localhost:8000 and docs 
  at http://localhost:8000/docs. 

## Project Structure                                                                                 
                                                                                                    
  Haushalt/                                                                                         
  ├── backend/                      # FastAPI Python Backend                                        
  │   ├── app/                                                                                      
  │   │   ├── api/v1/              # REST API endpoints                                             
  │   │   │   ├── auth.py          # Register, login, OAuth, refresh                                
  │   │   │   ├── users.py         # User profile                                                   
  │   │   │   ├── households.py    # Household CRUD, members, invite codes                          
  │   │   │   ├── chores.py        # Chore management, prebuilt templates                           
  │   │   │   ├── assignments.py   # Complete, skip, toggle chores                                  
  │   │   │   └── points.py        # Leaderboard, stats                                             
  │   │   ├── models/              # SQLAlchemy ORM + Pydantic schemas                              
  │   │   ├── services/            # Business logic (OOP design)                                    
  │   │   ├── core/                # Security, permissions, exceptions                              
  │   │   ├── db/                  # Database session, init with seed data                          
  │   │   ├── websocket/           # Real-time updates manager                                      
  │   │   └── main.py              # FastAPI app entry                                              
  │   ├── requirements.txt                                                                          
  │   └── .env.example                                                                              
  │                                                                                                 
  └── frontend/                     # React + TypeScript Frontend                                   
      ├── src/                                                                                      
      │   ├── api/                 # API client functions                                           
      │   ├── components/                                                                           
      │   │   ├── common/          # Button, Card, Input, Modal, Badge, Avatar                      
      │   │   └── chores/          # ChoreCard with SkipButton                                      
      │   ├── contexts/            # Auth, Household, WebSocket providers                           
      │   ├── hooks/               # useChores, useAssignments, usePoints, etc.                     
      │   ├── layouts/             # MainLayout, AuthLayout                                         
      │   ├── pages/               # Dashboard, Chores, Leaderboard, Members                        
      │   ├── store/               # Zustand state management                                       
      │   ├── styles/              # Tailwind + chalk paint colors                                  
      │   └── types/               # TypeScript interfaces                                          
      ├── package.json                                                                              
      └── tailwind.config.js       # Custom chalk paint color palette                               
                                                                                                    
## Key Features Implemented                                                                          
                                                                                                    
  1. Multi-user Households - Create/join households with invite codes                               
  2. Chores Management - Regular (toggle) and irregular (timeframe) chores                          
  3. Assignment System - Assign chores to members with rotation support                             
  4. Points/Gamification - Weekly, monthly, all-time leaderboards                                   
  5. Skip Functionality - Grey transparent button requiring admin password                          
  6. Real-time Updates - WebSocket for live status changes                                          
  7. Dashboard - Color-coded overview (green=completed, blue=todo, yellow=due today, red=overdue)