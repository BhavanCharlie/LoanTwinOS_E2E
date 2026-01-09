# LoanTwin OS (Complete E2E)

> **AI-Powered Loan Document Intelligence Platform**  
> Transform complex loan agreements into actionable digital insights

LoanTwin OS turns long-form loan agreements (PDF) into:
- **Digital Loan Record (DLR)** - Structured JSON with AI-extracted metadata
- **Clause Explorer** - Intelligent search with page-level citations
- **Obligation Calendar** - Automated compliance tracking with due dates
- **Secondary Trade Due Diligence Pack** - Risk assessment and transferability analysis
- **Decision Objects** - Automated decision analysis for transfer, covenant, and obligation monitoring
- **Verification Workflow** - Confidence heatmap and human-in-the-loop verification
- **Loan Intelligence Timeline** - Chronological event tracking and history
- **Enhanced AI Copilot** - Context-aware assistant with workflow insights
- **Exportable PDF Memos** - Professional Transfer Memos and Compliance Snapshots

---

## 🏗️ System Architecture

### Complete End-to-End Flow

```mermaid
graph TB
    subgraph "Client Layer"
        USER[👤 User Browser]
    end
    
    subgraph "Frontend - Next.js 14"
        UI[React UI Components]
        API_CLIENT[API Client Layer]
        PAGES[Pages: Workspace/DLR/Clauses/Obligations/Trade Pack/Timeline]
    end
    
    subgraph "Backend - FastAPI"
        ROUTER[API Routers]
        SERVICES[Document Processing Services]
        EXTRACTOR[AI Legal Extractor]
        DB_LAYER[SQLModel ORM]
    end
    
    subgraph "Data Layer"
        SQLITE[(SQLite Database)]
        FILES[PDF Storage]
    end
    
    subgraph "AI Processing Pipeline"
        PDF_PARSE[PyMuPDF Parser]
        NLP[Legal NLP Engine]
        CLAUSE_DETECT[Clause Detection]
        METADATA_EXTRACT[Metadata Extraction]
    end
    
    USER -->|HTTP/3005| UI
    UI --> API_CLIENT
    API_CLIENT -->|REST API/8005| ROUTER
    ROUTER --> SERVICES
    SERVICES --> EXTRACTOR
    EXTRACTOR --> PDF_PARSE
    PDF_PARSE --> NLP
    NLP --> CLAUSE_DETECT
    NLP --> METADATA_EXTRACT
    SERVICES --> DB_LAYER
    DB_LAYER --> SQLITE
    SERVICES --> FILES
    
    style USER fill:#4A90E2
    style UI fill:#50C878
    style ROUTER fill:#FF6B6B
    style EXTRACTOR fill:#FFD93D
    style SQLITE fill:#A8DADC
```

---

## 🎨 Frontend Architecture

### Technology Stack
- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: CSS Variables + Modern CSS
- **State Management**: React Hooks
- **API Communication**: Fetch API

### Component Structure

```mermaid
graph LR
    subgraph "App Router Structure"
        LAYOUT[layout.tsx<br/>Global Layout]
        HOME[page.tsx<br/>Workspace]
        DLR[dlr/page.tsx<br/>Digital Loan Record]
        CLAUSES[clauses/page.tsx<br/>Clause Explorer]
        OBLIGATIONS[obligations/page.tsx<br/>Obligation Calendar]
        TRADE[trade-pack/page.tsx<br/>Due Diligence]
        TIMELINE[timeline/page.tsx<br/>Event Timeline]
        LOGIN[login/page.tsx<br/>Authentication]
        PROFILE[profile/page.tsx<br/>User Profile]
    end
    
    subgraph "Shared Components"
        CHAT[ChatAssistant.tsx<br/>AI Chat Interface]
        HEATMAP[ConfidenceHeatmap.tsx<br/>Verification Heatmap]
    end
    
    subgraph "Utilities"
        API[lib/api.ts<br/>API Client]
        STYLES[styles/globals.css<br/>Design System]
    end
    
    LAYOUT --> HOME
    LAYOUT --> DLR
    LAYOUT --> CLAUSES
    LAYOUT --> OBLIGATIONS
        LAYOUT --> TRADE
        LAYOUT --> TIMELINE
        LAYOUT --> LOGIN
        LAYOUT --> PROFILE
    
    HOME --> CHAT
    DLR --> API
    CLAUSES --> API
    OBLIGATIONS --> API
    TRADE --> API
    
    API --> STYLES
    
    style LAYOUT fill:#667EEA
    style API fill:#F6AD55
    style CHAT fill:#68D391
```

### Key Features
- **Multi-Document Upload**: Drag-and-drop interface with progress tracking
- **Real-time Processing**: Live status updates during AI extraction
- **Intelligent Search**: Full-text search across clauses with highlighting
- **Responsive Design**: Mobile-first approach with adaptive layouts
- **Dark Mode Ready**: CSS variable-based theming

---

## ⚙️ Backend Architecture

### Technology Stack
- **Framework**: FastAPI 0.115.6
- **ORM**: SQLModel 0.0.22
- **Database**: SQLite (production-ready with migrations)
- **PDF Processing**: PyMuPDF (fitz) 1.24.10
- **Server**: Uvicorn with async support

### Service Architecture

```mermaid
graph TB
    subgraph "API Layer - FastAPI"
        MAIN[main.py<br/>Application Entry]
        HEALTH[health.py<br/>Health Checks]
        LOANS[loans.py<br/>Loan Management]
        DOCS[documents.py<br/>Document Upload]
        AUTH[auth.py<br/>Authentication]
        FEATURES[features.py<br/>Feature Flags]
        DECISIONS[decisions.py<br/>Decision Objects]
        VERIFICATION[verification.py<br/>Verification]
        TIMELINE_ROUTER[timeline.py<br/>Timeline]
        COPILOT[copilot.py<br/>AI Copilot]
        MEMOS[memos.py<br/>PDF Generation]
    end
    
    subgraph "Business Logic"
        EXTRACTOR_SVC[extractor.py<br/>Legal Document Processor]
        
        subgraph "AI Extraction Pipeline"
            LOAD[Document Loader]
            CLAUSE_EXT[Clause Extractor]
            META[Metadata Analyzer]
            TRANSFER[Transferability Analysis]
            COVENANT[Covenant Detection]
            OBLIG[Obligation Extraction]
        end
    end
    
    subgraph "Data Models"
        TABLES[tables.py<br/>SQLModel Tables]
        SCHEMAS[schemas.py<br/>Pydantic Schemas]
    end
    
    subgraph "Database"
        DB[db.py<br/>Engine & Session]
        SQLITE_DB[(loan_twin.db)]
    end
    
    MAIN --> HEALTH
    MAIN --> LOANS
    MAIN --> DOCS
    MAIN --> AUTH
    MAIN --> FEATURES
    MAIN --> DECISIONS
    MAIN --> VERIFICATION
    MAIN --> TIMELINE_ROUTER
    MAIN --> COPILOT
    MAIN --> MEMOS
    
    LOANS --> EXTRACTOR_SVC
    DOCS --> EXTRACTOR_SVC
    
    EXTRACTOR_SVC --> LOAD
    LOAD --> CLAUSE_EXT
    LOAD --> META
    META --> TRANSFER
    META --> COVENANT
    META --> OBLIG
    
    LOANS --> TABLES
    DOCS --> TABLES
    TABLES --> DB
    DB --> SQLITE_DB
    
    style MAIN fill:#FF6B6B
    style EXTRACTOR_SVC fill:#FFD93D
    style TABLES fill:#A8DADC
    style SQLITE_DB fill:#457B9D
```

### Database Schema

```mermaid
erDiagram
    USER ||--o{ LOAN : creates
    LOAN ||--o{ DOCUMENT : contains
    LOAN ||--o{ CLAUSE : has
    LOAN ||--o{ OBLIGATION : tracks
    LOAN ||--o{ TRADE_CHECK : generates
    LOAN ||--o{ AUDIT_LOG : logs
    LOAN ||--o{ DECISION_OBJECT : has
    LOAN ||--o{ VERIFICATION_REVIEW : tracks
    LOAN ||--o{ TIMELINE_EVENT : contains
    USER ||--o{ AUDIT_LOG : performs
    USER ||--o{ VERIFICATION_REVIEW : creates
    USER ||--o{ FEATURE_FLAG : configures
    
    USER {
        int id PK
        string full_name
        string email UK
        string hashed_password
        string role
        datetime created_at
    }
    
    LOAN {
        int id PK
        string name
        string agreement_date
        date closing_date
        string governing_law
        json dlr_json
        int creator_id FK
    }
    
    DOCUMENT {
        int id PK
        string filename
        string stored_path
        string status
        int loan_id FK
    }
    
    CLAUSE {
        int id PK
        string heading
        text body
        int page_start
        int page_end
        int loan_id FK
    }
    
    OBLIGATION {
        int id PK
        string role
        string title
        text details
        date due_date
        string status
        int loan_id FK
    }
    
    TRADE_CHECK {
        int id PK
        string category
        string item
        string risk_level
        text rationale
        int loan_id FK
    }
    
    DECISION_OBJECT {
        int id PK
        int loan_id FK
        string decision_type
        string risk_level
        int trade_ready_score
        string blocking_issues
        string recommended_actions
        string reviewer_state
        float ai_confidence
    }
    
    VERIFICATION_REVIEW {
        int id PK
        int loan_id FK
        string entity_type
        int entity_id
        int reviewer_user_id FK
        string review_status
        float confidence_score
    }
    
    TIMELINE_EVENT {
        int id PK
        int loan_id FK
        string event_type
        date event_date
        string title
        text description
        string severity
    }
    
    FEATURE_FLAG {
        int id PK
        string flag_name UK
        boolean enabled
        int workspace_id FK
    }
```

### AI Processing Pipeline

The Legal Extractor uses advanced NLP patterns to:
1. **Parse PDF Structure**: Extract text with page-level precision
2. **Detect Clauses**: Identify numbered sections and headings using regex patterns
3. **Extract Metadata**: 
   - Governing law detection (New York, Delaware, England, etc.)
   - Agreement dates and parties
   - Currency and facility information
4. **Analyze Transferability**: Detect assignment provisions and consent requirements
5. **Extract Covenants**: Identify financial and operational covenants
6. **Generate Obligations**: Create compliance calendar with due dates
7. **Risk Assessment**: Build trade pack with transferability analysis

---

## 🚀 Quick Start

### Prerequisites
- Docker & Docker Compose
- 4GB RAM minimum
- Modern web browser

### Installation

```bash
# Clone the repository
git clone https://github.com/samalpartha/LoanTwinOS_E2E.git
cd LoanTwinOS_E2E

# Start the application
docker compose up --build
```

### Access Points
- **Frontend**: http://localhost:3005
- **Backend API**: http://localhost:8005
- **API Health Check**: http://localhost:8005/api/health
- **API Docs (Swagger)**: http://localhost:8005/docs

---

## 🎯 Enterprise Features Workflow

### Complete Testing Workflow

1. **Load Sample Data** → Click "⚡ Load Sample Deal Set"
2. **Generate Decisions** → DLR → Analysis tab → "Generate Decisions"
3. **Verify Extractions** → DLR → Details tab → View heatmap → Click "Verify"
4. **View Timeline** → Click "Timeline" tab → See chronological events
5. **Use Copilot** → Click 💬 icon → Ask "What should I do next?"
6. **Export Memos** → Trade Pack → Download Transfer Memo PDF

### Decision Objects
- **Transfer Due Diligence**: Trade-ready score (0-100), blocking issues, recommended actions
- **Covenant Monitoring**: Risk assessment, monitoring recommendations
- **Obligation Monitoring**: Overdue alerts, upcoming deadlines

### Verification Workflow
- **Confidence Heatmap**: Visual representation of extraction confidence
- **Auto-Review Detection**: Items with confidence < 90% flagged automatically
- **Review Sign-Off**: "Verify" or "Request Correction" with comments
- **Audit Trail**: Complete history of all verification actions

### Timeline Events
- Auto-generated from: Agreement dates, obligations, decisions
- Event types: Agreement Signed, Amendments, Obligations Due, Covenant Tests, Transfers, Breaches, Cures
- Export as JSON for external analysis

### Enhanced Copilot
- **Context-Aware**: Suggestions change based on current page (DLR/Clauses/Obligations/Trade)
- **Workflow Insights**: "What should I do next?" provides actionable recommendations
- **Action Buttons**: Click to jump directly to relevant sections
- **Smart Responses**: Answers questions about covenants, obligations, transfers

### PDF Memos
- **Transfer Memo**: Trade-ready score, risk items, blocking issues, evidence citations
- **Compliance Snapshot**: Obligations due next 90 days, covenant status, recent changes
- Professional formatting with tables and styling

---

## 📋 Demo Workflow

### 1. Create Loan Workspace
```bash
POST /api/loans
{
  "name": "Boeing Credit Agreement 2024"
}
```

### 2. Upload Documents
- Drag & drop PDF files (Credit Agreement, Side Letters, Amendments)
- Multi-file support for comprehensive deal analysis

### 3. Process Documents
- AI extracts clauses, obligations, and metadata
- Generates Digital Loan Record (DLR)
- Creates compliance calendar

### 4. Explore Results
- **DLR Analysis**: View structured deal data with AI confidence scores
  - Generate Decision Objects (transfer, covenant, obligation monitoring)
  - View confidence heatmap and verification status
- **Clause Explorer**: Search and navigate agreement sections
- **Obligations**: Track reporting requirements and deadlines
- **Trade Pack**: Review transferability and risk factors
- **Timeline**: View chronological loan events and history
- **Copilot**: Ask context-aware questions and get workflow insights

### 5. Enable Enterprise Features (Optional)
```bash
# Enable all features via API
curl -X POST http://localhost:8005/api/features \
  -H "Content-Type: application/json" \
  -d '{"flag_name": "decisions", "enabled": true}'

# Or via environment variables
ENABLE_DECISIONS=true \
ENABLE_TIMELINE=true \
ENABLE_VERIFICATION_UPGRADES=true \
ENABLE_COPILOT_UPGRADES=true \
ENABLE_MEMOS=true \
docker compose up
```

### 6. Export & Share
- **Export DLR**: Download as JSON
- **Export Timeline**: Download as JSON
- **Export Memos**: Download Transfer Memo PDF or Compliance Snapshot PDF

---

## 🔌 Key API Endpoints

### Loan Management
```
POST   /api/loans                              # Create new loan
POST   /api/loans/sample                       # Load sample data
GET    /api/loans/{loanId}                     # Get loan details
GET    /api/loans/{loanId}/dlr                 # Get Digital Loan Record
```

### Document Processing
```
POST   /api/loans/{loanId}/documents           # Upload document
POST   /api/loans/{loanId}/process-document/{documentId}  # Process with AI
GET    /api/loans/{loanId}/documents           # List documents
```

### Analysis & Search
```
GET    /api/loans/{loanId}/clauses?query=...   # Search clauses
GET    /api/loans/{loanId}/obligations         # Get compliance calendar
GET    /api/loans/{loanId}/trade-pack          # Get due diligence pack
```

### Authentication
```
POST   /api/auth/register                      # User registration
POST   /api/auth/login                         # User login
POST   /api/auth/social-login                  # OAuth login
```

### Decision Objects (Enterprise)
```
POST   /api/loans/{loanId}/decisions/generate  # Auto-generate decisions
GET    /api/loans/{loanId}/decisions            # List decisions
GET    /api/loans/{loanId}/decisions/{id}       # Get decision
PUT    /api/loans/{loanId}/decisions/{id}/review # Update review status
```

### Verification (Enterprise)
```
GET    /api/loans/{loanId}/verification/status  # Get verification status
GET    /api/loans/{loanId}/verification/heatmap # Get confidence heatmap
POST   /api/loans/{loanId}/verification/review  # Submit review
GET    /api/loans/{loanId}/verification/reviews # List reviews
```

### Timeline (Enterprise)
```
GET    /api/loans/{loanId}/timeline             # Get timeline events
POST   /api/loans/{loanId}/timeline             # Create manual event
GET    /api/loans/{loanId}/timeline/export      # Export timeline JSON
```

### Copilot (Enterprise)
```
GET    /api/loans/{loanId}/copilot/suggestions  # Get suggested questions
POST   /api/loans/{loanId}/copilot/query        # Enhanced query
```

### Memos (Enterprise)
```
GET    /api/loans/{loanId}/memos/transfer        # Generate Transfer Memo PDF
GET    /api/loans/{loanId}/memos/compliance      # Generate Compliance Snapshot PDF
```

### Feature Flags
```
GET    /api/features                            # List all feature flags
GET    /api/features/{flag_name}                # Get flag status
POST   /api/features                            # Create/update flag
```

---

## 🛠️ Technology Stack Summary

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Next.js 14 | React framework with App Router |
| **UI Language** | TypeScript | Type-safe development |
| **Styling** | CSS Variables | Modern, themeable design system |
| **Backend** | FastAPI | High-performance async API |
| **ORM** | SQLModel | Type-safe database operations |
| **Database** | SQLite | Embedded relational database |
| **PDF Processing** | PyMuPDF | Fast PDF parsing and text extraction |
| **PDF Generation** | ReportLab 4.0.9 | Professional memo generation |
| **AI/NLP** | Custom Regex + Pattern Matching | Legal document intelligence |
| **Containerization** | Docker Compose | Multi-service orchestration |
| **API Docs** | OpenAPI/Swagger | Auto-generated API documentation |

---

## 📊 Features

### ✅ Core Capabilities
- [x] Multi-document PDF upload and processing
- [x] AI-powered clause extraction with page references
- [x] Automated obligation calendar generation
- [x] Transferability and risk analysis
- [x] Full-text search across all clauses
- [x] Digital Loan Record (DLR) generation
- [x] User authentication and authorization
- [x] Sample data for quick demos
- [x] Responsive web interface
- [x] RESTful API with OpenAPI documentation

### 🔮 Advanced Features
- Confidence scoring for AI extractions
- Cross-document reference detection
- Covenant compliance tracking
- Secondary market due diligence automation
- Audit logging for all operations

### 🚀 Enterprise Features (New)
- **Decision Objects**: Automated analysis for transfer due diligence, covenant monitoring, and obligation tracking
  - Trade-ready score calculation (0-100)
  - Blocking issues identification
  - Recommended actions generation
  - Review workflow with sign-off
  
- **Verification Workflow**: Evidence-grade human-in-the-loop verification
  - Confidence heatmap visualization
  - Auto-detection of items needing review (confidence < 90%)
  - Review sign-off with comments
  - Complete audit trail
  
- **Loan Intelligence Timeline**: Chronological event tracking
  - Auto-generation from loan data
  - Event types: Agreement Signed, Amendments, Obligations, Covenant Tests, Transfers, Breaches, Cures
  - Severity levels (INFO/WARN/CRITICAL)
  - JSON export functionality
  
- **Enhanced AI Copilot**: Context-aware assistant
  - Suggested questions based on current page context
  - Workflow insights ("What should I do next?")
  - Action buttons to jump to relevant sections
  - Role-aware responses
  
- **Exportable PDF Memos**: Professional document generation
  - Transfer Memo PDF (trade-ready score, risk items, evidence)
  - Compliance Snapshot PDF (obligations, covenant status)
  - Professional formatting with tables and styling
  
- **Feature Flag System**: Safe feature rollout
  - Environment variable and database-backed flags
  - Per-workspace feature control
  - All new features opt-in (default OFF)

---

## 🔐 Default Login Credentials

For testing purposes, a default user is created:
- **Email**: `test@loantwin.com`
- **Password**: `test123`

Or use social login buttons (X, Facebook, LinkedIn) for quick access.

## 🎛️ Feature Flags

All enterprise features are behind feature flags (default: OFF). Enable via:

**API:**
```bash
POST /api/features
{"flag_name": "decisions", "enabled": true}
```

**Environment Variables:**
- `ENABLE_DECISIONS=true`
- `ENABLE_TIMELINE=true`
- `ENABLE_VERIFICATION_UPGRADES=true`
- `ENABLE_COPILOT_UPGRADES=true`
- `ENABLE_MEMOS=true`

## 📝 License

This project is part of a hackathon submission and is provided as-is for demonstration purposes.

---

## 👥 Team

**Architecture & Development**: Enterprise-grade loan document intelligence platform

---

## 🔗 Links

- **Repository**: https://github.com/samalpartha/LoanTwinOS_E2E
- **Live Demo**: http://localhost:3005 (after running locally)
- **API Documentation**: http://localhost:8005/docs
- **Health Check**: http://localhost:8005/api/health
