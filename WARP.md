# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

This is an **Infrastructure Alert Analyzer** - a comprehensive visualization tool that groups contextually related infrastructure alerts to reduce Mean Time to Resolution (MTTR) and provides ML-powered deployment risk predictions.

The system combines **graph algorithms** with **machine learning** to:
1. Model infrastructure dependencies as a graph and use algorithms like BFS and Union-Find to identify related alerts and their root causes
2. Use machine learning to predict the likelihood of production deployments resulting in emergency reversion
3. Provide real-time visualization using D3.js for infrastructure topology and alert relationships

## Architecture

This is a **full-stack application** with three main components:

### Backend (Python/Flask)
- **Main entry**: `backend/app.py` - Flask application with blueprint-based API structure
- **API endpoints**: Three main blueprints in `backend/api/`:
  - `alerts.py` - Alert management and grouping endpoints
  - `graph.py` - Infrastructure graph analysis and visualization data
  - `predictions.py` - ML-powered deployment risk predictions
- **Core algorithm**: `backend/utils/graph_algorithms.py` contains:
  - `GraphAnalyzer` class with NetworkX-based dependency graph
  - `UnionFind` implementation for alert grouping
  - BFS traversal for finding affected services
  - Centrality analysis for identifying critical services

### Frontend (React.js)
- **Main app**: `frontend/src/App.js` - React Router setup with Material-UI theming
- **State management**: Redux store with Material-UI components
- **Visualization**: D3.js for interactive infrastructure topology graphs
- **Components**: Dashboard, AlertsView, GraphVisualization, DeploymentPredictor

### ML Models
- **Core model**: `ml-models/models/deployment_risk_predictor.py`
- **Algorithm**: Gradient Boosting Classifier with feature preprocessing
- **Features**: code_changes, test_coverage, previous_failures, deployment_time, team_experience, code_complexity, dependencies_changed
- **Training**: `ml-models/training/train_models.py`

## Common Development Commands

### Backend Development
```bash
# Setup virtual environment (run from backend/ directory)
python -m venv venv

# Activate environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run development server
python app.py
# Server runs on http://localhost:5000

# Run tests
python -m pytest tests/

# Environment setup
echo "FLASK_DEBUG=True" > .env
echo "SECRET_KEY=your-secret-key-here" >> .env
```

### Frontend Development
```bash
# Setup (run from frontend/ directory)
npm install

# Start development server
npm start
# Serves on http://localhost:3000 with proxy to backend

# Run tests
npm test

# Build for production
npm run build
```

### ML Model Operations
```bash
# Train models (run from ml-models/training/)
python train_models.py

# Run model evaluation (run from ml-models/)
python -m pytest evaluation/
```

### Full Application Startup
```bash
# Terminal 1 - Backend
cd backend
python app.py

# Terminal 2 - Frontend  
cd frontend
npm start

# Access dashboard at http://localhost:3000
```

## Key API Endpoints

### Alerts
- `GET /api/alerts/` - Get all infrastructure alerts
- `GET /api/alerts/grouped` - Get contextually grouped alerts using Union-Find algorithm
- `POST /api/alerts/root-cause` - Analyze root cause using graph traversal
- `GET /api/alerts/{id}` - Get specific alert details

### Graph Analysis
- `GET /api/graph/infrastructure` - Get complete dependency graph
- `POST /api/graph/affected-services` - Find services affected by failure using BFS
- `POST /api/graph/dependency-path` - Find shortest path between services
- `GET /api/graph/critical-services` - Get services with high betweenness centrality
- `GET /api/graph/visualization-data` - Get D3.js formatted graph data

### ML Predictions
- `POST /api/predictions/deployment-risk` - Predict deployment risk
- `GET /api/predictions/historical-analysis` - Get historical deployment data
- `GET /api/predictions/model-metrics` - Get model performance metrics

## Key Technical Concepts

### Graph Algorithms Implementation
- **BFS Traversal**: `find_affected_services_bfs()` in GraphAnalyzer traverses dependency graph to find services affected by failures
- **Union-Find**: `group_related_alerts()` uses disjoint set data structure to group contextually related alerts
- **Centrality Analysis**: NetworkX betweenness centrality to identify critical infrastructure services
- **Infrastructure Graph**: NetworkX DiGraph models service dependencies with weighted edges

### ML Model Architecture
- **Features**: 7 engineered features including code metrics, team experience, and deployment timing
- **Preprocessing**: StandardScaler for numerical features, LabelEncoder for categorical variables
- **Model**: GradientBoostingClassifier (89% accuracy, 91% AUC-ROC)
- **Output**: Risk probability, risk class, and risk level (low/medium/high)

## Technology Stack Dependencies

**Backend**:
- Flask 2.3.3 with CORS support
- NetworkX 3.1 for graph algorithms
- scikit-learn 1.3.0 for ML models
- pandas/numpy for data processing
- kafka-python for message streaming
- ibm-db for database connectivity

**Frontend**:
- React 18.2.0 with React Router
- Redux Toolkit for state management
- Material-UI (MUI) for components
- D3.js 7.8.5 for graph visualization
- axios for API communication

## Development Notes

### Graph Algorithm Testing
- Mock infrastructure graph is created in `GraphAnalyzer._create_sample_infrastructure_graph()`
- 10 sample services with realistic dependency relationships
- Test different failure scenarios by changing the `failed_service` parameter in BFS calls

### ML Model Training
- Sample data generator available: `generate_sample_training_data()` creates 1000 training samples
- Risk score calculation combines multiple factors with realistic weightings
- Model saves/loads using joblib with preprocessing pipelines

### Visualization Data Flow
1. Backend graph algorithms generate NetworkX graph
2. `get_visualization_data()` endpoint formats data for D3.js consumption
3. Frontend D3.js components render interactive infrastructure topology
4. Status colors: critical(#ff4444), warning(#ffaa00), healthy(#44ff44)

### Performance Targets
- MTTR target: < 30 minutes
- Alert grouping accuracy: > 90%
- ML prediction accuracy: 89%
- API response time: < 200ms per prediction

## File Structure Specifics

```
backend/
├── app.py                 # Main Flask application
├── api/                  # Blueprint-based API endpoints
│   ├── alerts.py         # Alert management
│   ├── graph.py          # Graph analysis
│   └── predictions.py    # ML predictions
└── utils/
    └── graph_algorithms.py  # Core graph algorithms

ml-models/
├── models/
│   └── deployment_risk_predictor.py  # Main ML model
└── training/
    └── train_models.py               # Training scripts

frontend/src/
├── App.js               # Main React application
├── components/          # React components
├── services/           # API service calls
└── store/              # Redux store
```
