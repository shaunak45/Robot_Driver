# Robot Driver

Robot Driver is a Python-based automation tool that uses **Playwright** and **FastAPI** to perform website tasks automatically — such as finding the product on amazon/ e-bay. It also integrates **AI (Gemini LLM)** to understand natural language goals and execute them dynamically.

---

## Installation

### 1. Create a Python Virtual Environment
Use the package manager [pip](https://pip.pypa.io/en/stable/) to install dependencies.

```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Clone the repo
```bash
git clone https://github.com/shaunak45/Robot_Driver.git
cd Robot_Driver
```

### 3. Install the dependencies
```bash
pip install -r requirements.txt
```

### 4. Create a .env file in the project root with the following content
```bash
GOOGLE_API_KEY="API_KEY"
```

### 5. Run the application
```bash
uvicorn app:app --reload
```
---

## Live Deployment

**Deployed on Google Cloud Run:**  
[https://robot-driver-356335155071.us-central1.run.app/](https://robot-driver-356335155071.us-central1.run.app/)

---

![Demo](static/Demo.gif)

