python excel_read.py
        |
python excel_ai.py
        |
  save_answers.py
        |


First After adding questions to the excel and we will run this file:--python excel_read.py this file shows you the questions which we added in this.

After that, run this file
##Run It
python excel_ai.py

Now:

Excel questions go to AI
AI generates answers automatically

After that run python save_answers.py this file --> after that go to the open file and open ai answers you can see excel and answers are added successfully.




# DeepEval Python — AI Testing Automation Project

## Project Overview

This project demonstrates a beginner-level AI Testing and Automation workflow using:

* Python
* Ollama
* Pandas
* Pytest
* DeepEval
* Excel Automation

The project reads questions from an Excel file, sends them to a local AI model using Ollama, saves AI-generated answers into another Excel file, and validates responses using pytest.

---

# Technologies Used

| Technology    | Purpose                       |
| ------------- | ----------------------------- |
| Python        | Main programming language     |
| Ollama        | Runs local AI models          |
| Pandas        | Reads and writes Excel files  |
| Pytest        | Validates AI responses        |
| DeepEval      | AI evaluation framework       |
| Excel (.xlsx) | Input and output data storage |

---
---

# What Each File Does

| File Name        | Purpose                                 |
| ---------------- | --------------------------------------- |
| Questions.xlsx   | Stores input questions                  |
| AI_Answers.xlsx  | Stores AI-generated answers             |
| excel_read.py    | Reads Excel file using pandas           |
| ollama_test.py   | Tests Ollama AI connection              |
| excel_ai.py      | Reads Excel and sends questions to AI   |
| save_answers.py  | Saves AI answers into Excel             |
| test_ai.py       | Validates AI responses using pytest     |
| test_deepeval.py | DeepEval learning and LLMTestCase usage |
| test_sample.py   | Basic pytest learning example           |

---

# Step-by-Step Implementation

## 1. Virtual Environment Creation

Created a Python virtual environment for isolated package management.

### Command

```powershell
python -m venv venv
```

### Activation

```powershell
.\venv\Scripts\Activate.ps1
```

---

## 2. Package Installation

Installed required libraries.

### Command

```powershell
pip install deepeval pytest pandas openpyxl ollama
```

---

## 3. Excel Reading — `excel_read.py`
### Purpose
Reads questions from Excel using pandas.
### Concepts Learned
* pandas
* DataFrames
* Excel handling

---

## 4. Ollama Connection Testing — `ollama_test.py`
### Purpose
Checks whether Python can communicate with Ollama AI successfully.
### Concepts Learned
* Local LLM integration
* Prompt handling
* AI response retrieval

---

## 5. Excel + AI Automation — `excel_ai.py`
### Workflow

```text
Excel Questions
      ↓
Python Loop
      ↓
Ollama AI
      ↓
AI Responses
```
---

## 6. Saving AI Answers — `save_answers.py`
### Purpose
Saves AI-generated answers into a new Excel file.


## 7. Pytest Validation — `test_ai.py`
### Purpose
Automatically validates AI responses.

### Meaning of Validation
```python
assert "programming" in answer.lower()
```
Checks whether AI response contains expected information.
---

## 8. DeepEval Basics — `test_deepeval.py`

### Purpose

Understanding DeepEval structure and AI evaluation concepts.

---

# AI Testing Workflow

```text
Questions.xlsx
      ↓
excel_read.py
      ↓
excel_ai.py
      ↓
Ollama AI
      ↓
save_answers.py
      ↓
AI_Answers.xlsx
      ↓
test_ai.py
      ↓
pytest validation
      ↓
test_deepeval.py
      ↓
DeepEval concepts
```
# Final Outcome

Successfully implemented:

✅ Excel automation
✅ Local AI integration using Ollama
✅ AI-generated responses
✅ AI response validation using pytest
✅ Basic DeepEval understanding
✅ Beginner AI testing workflow

# Conclusion

This project helped understand how AI applications can be:

* automated,
* integrated,
* tested,
* validated,
* and evaluated

using Python-based AI Testing workflows.
Fabricated means the AI made up something.

Factual means the AI gave wrong facts.

Logical means the AI answer does not make sense or has contradiction.

Contextual means the AI answer is not matching the question.