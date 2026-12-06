# 🛡️ FraudGuard — 3D Risk Intelligence Platform

### DETECT THE RISK. EXPLAIN THE SIGNAL. PROTECT THE TRANSACTION.

<p align="center">
  <img src="https://img.shields.io/badge/AI-XGBoost-1E40AF?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/ENGINE-Hybrid%20Rules-DC2626?style=for-the-badge" />
  <img src="https://img.shields.io/badge/SECURITY-JWT%20%7C%20RBAC-0F766E?style=for-the-badge" />
  <img src="https://img.shields.io/badge/MONITORING-PSI%20Drift-7C3AED?style=for-the-badge" />
  <img src="https://img.shields.io/badge/VISUALIZATION-Three.js-111827?style=for-the-badge" />
</p>

<p align="center">
  <strong>An intelligent, end-to-end fraud detection and risk intelligence platform.</strong>
  <br/>
  Combining machine learning, behavioral analytics, explainable AI, adaptive security controls, and an immersive 3D command center.
</p>

<p align="center">
  <a href="https://fraudguard-2emw.onrender.com/">
    <img src="https://img.shields.io/badge/🚀_LAUNCH_LIVE_PLATFORM-0EA5E9?style=for-the-badge&logoColor=white" />
  </a>
  <a href="https://github.com/Sneha-ops3124/FraudGuard">
    <img src="https://img.shields.io/badge/💻_EXPLORE_SOURCE_CODE-111827?style=for-the-badge&logo=github&logoColor=white" />
  </a>
</p>

---

## ⚡ THE MISSION

> *In financial systems, every transaction tells a story. FraudGuard identifies the ones that don't add up.*

Financial fraud is becoming increasingly sophisticated. Traditional detection approaches that rely on isolated rules or static thresholds can struggle to identify complex behavioral patterns, suspicious transaction velocity, and geographically impossible activity.

**FraudGuard** is designed to address this challenge through an intelligent, layered fraud detection architecture.

It combines an XGBoost-powered machine learning engine with behavioral velocity analysis, geolocation intelligence, hybrid decision rules, and explainable risk signals to evaluate transactions and support fraud investigation workflows.

But detection is only part of the problem.

FraudGuard also provides secure analyst access, step-up OTP verification, case review workflows, model drift monitoring, and an interactive Three.js-powered 3D command center.

**From transaction scoring to investigation and monitoring — FraudGuard brings fraud intelligence into one unified platform.**

---

## 🚀 LIVE EXPERIENCE

<p align="center">
  <a href="https://fraudguard-2emw.onrender.com/">
    <img src="https://img.shields.io/badge/EXPLORE_FRAUDGUARD-OPEN_LIVE_DEMO-0284C7?style=for-the-badge" />
  </a>
</p>

**Live Application:**  
https://fraudguard-2emw.onrender.com/

**Source Repository:**  
https://github.com/Sneha-ops3124/FraudGuard

---

## 🧠 CORE CAPABILITIES

### 01. AI-POWERED FRAUD DETECTION

**Machine learning meets intelligent transaction analysis.**

- XGBoost-based fraud classification.
- Precision-Recall AUC-oriented model optimization.
- Cost-minimized decision thresholding.
- Transaction-level risk scoring.
- Explainable risk indicators through SHAP.

### 02. BEHAVIORAL INTELLIGENCE

**Detect patterns that ordinary transaction checks can miss.**

FraudGuard incorporates behavioral signals to identify suspicious activity:

- Transaction velocity analysis.
- Impossible-travel detection using geolocation.
- Haversine distance-based geographic analysis.
- Rapid card-testing pattern detection.
- New device and unfamiliar country signals.
- Unusual spending behavior.

### 03. HYBRID RULES ENGINE

**Machine learning predictions strengthened by explicit security rules.**

The hybrid decision engine combines model-generated risk scores with configurable rule-based decisions.

| Decision | Condition |
|---|---|
| BLOCK | Fraud score ≥ 0.90 or high-severity block rule |
| REVIEW | Fraud score from 0.50 to below 0.90 or review rule |
| APPROVE | Fraud score below 0.50 with no blocking or review rule |

Additional rule-based controls include:

- Impossible-travel detection.
- Repeated small-value card-testing attempts.
- New device and foreign-country combinations.
- Unusual transaction amounts.

### 04. EXPLAINABLE AI — SHAP

**Know why a transaction was flagged.**

FraudGuard integrates SHAP-based risk explanations to provide insight into the signals influencing model predictions.

Instead of presenting only a fraud score, the platform helps analysts investigate the factors contributing to a suspicious decision.

### 05. SECURE ANALYST OPERATIONS

**Security is built into the workflow.**

- JWT-based authentication.
- Role-based access control.
- Admin, Analyst, and Viewer roles.
- Redis-backed session revocation.
- Failed-login protection with a 15-minute lockout after five failed attempts.
- Step-up OTP verification.
- Administrative audit logging.

### 06. MODEL DRIFT MONITORING

**A model should be monitored after deployment, not forgotten.**

FraudGuard incorporates Population Stability Index (PSI) monitoring to help identify changes in input data distributions.

- Live PSI drift monitoring.
- Champion model visibility.
- Model version tracking.
- Monitoring and audit workflows.

### 07. 3D COMMAND CENTER

**Fraud intelligence presented through an immersive interface.**

- Three.js-powered 3D visualization.
- Transaction risk command interface.
- Analyst review and alert workflows.
- Interactive transaction scoring sandbox.
- Model monitoring and audit sections.

---

## 🔬 THE INTELLIGENCE PIPELINE

FraudGuard combines machine learning predictions, behavioral features, and rule-based decision logic into a layered transaction evaluation workflow.

### Transaction Processing Architecture

```text
              TRANSACTION INPUT
                     |
                     v
           FEATURE EXTRACTION
                     |
          +----------+----------+
          |                     |
          v                     v
    BEHAVIORAL SIGNALS      TRANSACTION DATA
          |                     |
          +----------+----------+
                     |
                     v
             XGBOOST MODEL
                     |
                     v
              FRAUD SCORE
                     |
                     v
              SHAP ANALYSIS
                     |
                     v
             HYBRID RULES
                     |
          +----------+----------+
          |          |          |
          v          v          v
        BLOCK      REVIEW     APPROVE
          |          |          |
          +----------+----------+
                     |
                     v
             RISK MANAGEMENT
                     |
                     v
           ANALYST COMMAND CENTER
```

### Key Intelligence Components

| Component | Purpose |
|---|---|
| XGBoost | Machine learning-based fraud classification |
| PR-AUC Optimization | Evaluation approach for imbalanced fraud data |
| Behavioral Velocity | Detect unusual transaction frequency |
| Impossible Travel | Identify geographically implausible activity |
| Haversine Analysis | Calculate geographic distance |
| SHAP | Explain model risk contributions |
| Hybrid Rules | Apply explicit security decision policies |
| PSI | Monitor changes in data distributions |

---

## 🏗️ SYSTEM ARCHITECTURE

FraudGuard follows a modular architecture designed to separate transaction processing, machine learning, security, monitoring, and visualization.

```text
                   USER / ANALYST
                         |
                         v
              THREE.JS COMMAND CENTER
                         |
                         v
                 AUTHENTICATION
                    JWT + RBAC
                         |
                         v
                 APPLICATION API
                         |
             +-----------+-----------+
             |           |           |
             v           v           v
        TRANSACTION   SECURITY    MONITORING
        PROCESSING    CONTROLS    & AUDIT
             |           |           |
             v           v           v
        FEATURE      OTP + JWT    PSI DRIFT
        ENGINEERING  + REDIS      MONITORING
             |
             v
        XGBOOST MODEL
             |
             v
        SHAP EXPLANATIONS
             |
             v
        HYBRID RULES ENGINE
             |
             v
        BLOCK / REVIEW / APPROVE
             |
             v
        ANALYST CASE MANAGEMENT
```

---

## 🛠️ TECHNOLOGY STACK

| Category | Technologies |
|---|---|
| Programming Language | Python |
| Backend API | FastAPI |
| Machine Learning | XGBoost |
| Model Explainability | SHAP |
| Model Evaluation | Precision-Recall AUC |
| Security | JWT, RBAC, OTP |
| Session Infrastructure | Redis |
| Drift Monitoring | Population Stability Index |
| Geospatial Analysis | Haversine Distance |
| 3D Visualization | Three.js |
| Containerization | Docker, Docker Compose |
| Testing | Pytest |
| Deployment | Render |
| Version Control | Git, GitHub |

---

## 🧩 FRAUDGUARD COMMAND CENTER

The live platform provides multiple operational modules.

| Module | Functionality |
|---|---|
| Alert & Review Queue | Investigate suspicious transactions and review cases |
| Live Transaction Scorer | Evaluate individual transactions |
| Hybrid Rules & Step-Up OTP | Manage risk decisions and verification workflows |
| Model Drift & Audit Logs | Monitor model stability and security activity |
| Case Details | Inspect individual investigation records |

### Transaction Decision Lifecycle

```text
          NEW TRANSACTION
                 |
                 v
          RISK EVALUATION
                 |
        +--------+--------+
        |        |        |
        v        v        v
      BLOCK    REVIEW   APPROVE
        |        |        |
        v        v        v
     BLOCKED   ANALYST   CLEARED
               REVIEW
                 |
                 v
          FRAUD / LEGIT
             VERDICT
```

---

## 📂 PROJECT STRUCTURE

The repository is organized into dedicated data, model, source-code, and testing directories.

```text
FraudGuard/
│
├── data/
│   └── processed/       # Processed data resources
│
├── models/
│   └── v1/              # Versioned model resources
│
├── src/                 # Application source code
│
├── tests/               # Automated test suite
│
├── Dockerfile           # Container image configuration
│
├── docker-compose.yml   # Multi-service configuration
│
├── requirements.txt     # Python dependencies
│
├── .dockerignore
├── .gitignore
│
└── README.md
```

---

## ⚙️ GETTING STARTED

Want to run FraudGuard locally?

Follow the steps below.

### Prerequisites

- Python 3.10+
- pip
- Git
- Docker and Docker Compose (for containerized execution)

### 1. Clone the Repository

```bash
git clone https://github.com/Sneha-ops3124/FraudGuard.git

cd FraudGuard
```

### 2. Create a Virtual Environment

**Windows PowerShell:**

```powershell
python -m venv .venv

.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python -m venv .venv

source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Generate Data

```bash
python -m src.generate_data
```

### 5. Train the Model

```bash
python -m src.train
```

### 6. Start the API Server

```bash
uvicorn src.api.main:app --reload
```

The API server starts in development mode.

### 7. Run Tests

Open another terminal from the project root, activate the virtual environment, and execute:

```bash
pytest -v
```

---

## 🐳 DOCKER DEPLOYMENT

The repository includes Docker and Docker Compose configuration for containerized execution.

```bash
docker compose up --build
```

To stop the services:

```bash
docker compose down
```

Refer to the Docker configuration for the actual service definitions and exposed ports.

---

## 📊 MODEL EVALUATION OBJECTIVES

Fraud detection involves a significant class-imbalance challenge.

A model that simply predicts every transaction as legitimate can appear accurate while failing to identify actual fraud.

FraudGuard therefore emphasizes precision-recall-oriented evaluation and cost-sensitive threshold selection.

**Target evaluation objectives:**

| Metric | Target |
|---|---|
| Fraud Detection Recall | ≥ 80% |
| False Positive Rate on Legitimate Transactions | < 1% |
| Primary Evaluation | PR-AUC |
| Decision Optimization | Cost-minimized thresholding |

These are project evaluation targets, not claimed achieved results.

---

## 🔐 SECURITY & RISK MANAGEMENT

FraudGuard incorporates multiple layers of security controls.

| Security Layer | Implementation |
|---|---|
| Authentication | JWT |
| Authorization | Role-Based Access Control |
| Session Management | Redis-backed denylist |
| Login Protection | 15-minute lockout after five failed attempts |
| Transaction Verification | Step-up OTP |
| Monitoring | Administrative audit logs |
| Fraud Decisions | Hybrid ML and rule-based engine |

---

## 🎯 ENGINEERING HIGHLIGHTS

FraudGuard demonstrates the integration of multiple engineering disciplines:

- **Applied Machine Learning:** XGBoost-based classification for transaction risk analysis.
- **Imbalanced Learning Evaluation:** PR-AUC-oriented optimization and cost-sensitive thresholding.
- **Feature Engineering:** Behavioral velocity and geospatial transaction signals.
- **Explainable AI:** SHAP-based interpretation of model predictions.
- **Backend Engineering:** API-driven transaction scoring and operational workflows.
- **Application Security:** JWT authentication, RBAC, OTP verification, and session revocation.
- **Model Monitoring:** PSI-based data drift monitoring.
- **Data Visualization:** Interactive 3D command center with Three.js.
- **Testing & Deployment:** Pytest, Docker, and Render.

---

## 🔮 FUTURE ROADMAP

The next stage of FraudGuard can focus on deeper fraud intelligence and operational automation.

- [ ] Advanced behavioral anomaly detection.
- [ ] Enhanced model comparison and experiment tracking.
- [ ] Automated model retraining workflows.
- [ ] Advanced fraud pattern visualization.
- [ ] Expanded transaction analytics.
- [ ] More granular analyst investigation tools.
- [ ] Enhanced monitoring and observability.
- [ ] Additional security and compliance controls.

---

## 🤝 CONTRIBUTING

Have an idea that could make FraudGuard smarter or more secure?

Contributions, bug reports, feature requests, and suggestions are welcome.

### Contribution Workflow

1. Fork the repository.
2. Create a feature branch.
3. Implement your changes.
4. Run the available tests.
5. Commit and push your changes.
6. Submit a Pull Request.

```bash
git checkout -b feature/your-feature-name

git add .

git commit -m "feat: describe your improvement"

git push origin feature/your-feature-name
```

---

## 📜 LICENSE

See the repository's LICENSE file for licensing information.

---

## 👩‍💻 BUILT BY

### Sneha Sharma

Developer of FraudGuard — exploring the intersection of machine learning, financial security, intelligent risk analytics, and full-stack engineering.

<p align="center">
  <a href="https://github.com/Sneha-ops3124">
    <img src="https://img.shields.io/badge/GITHUB-Sneha--ops3124-181717?style=for-the-badge&logo=github" />
  </a>
  <a href="https://github.com/Sneha-ops3124/FraudGuard">
    <img src="https://img.shields.io/badge/PROJECT-FraudGuard-0EA5E9?style=for-the-badge" />
  </a>
  <a href="https://fraudguard-2emw.onrender.com/">
    <img src="https://img.shields.io/badge/LIVE_DEMO-Launch_Now-16A34A?style=for-the-badge" />
  </a>
</p>

---

<p align="center">
  <h2 align="center">🛡️ TRUST EVERY SIGNAL. QUESTION EVERY ANOMALY.</h2>
  <h3 align="center">STAY AHEAD OF FRAUD.</h3>
  <p align="center">
    <strong>FraudGuard — Intelligence Before Impact.</strong>
  </p>
  <p align="center">
    Built with ❤️ and a passion for intelligent security.
  </p>
</p>
