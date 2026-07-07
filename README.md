# 🌾 Kaggriculture_Agent

This is my submission for the **Kaggle Capstone Project: 5-Day AI Agents Intensive Vibe Coding Course with Google** under **Track 1: Agents for Good**.

**Kaggriculture_Agent** is an intelligent assistant designed to help farmers and agricultural professionals make data-driven decisions. It utilizes progressive disclosure to load expert agricultural tools on demand, ensuring a lean and efficient reasoning loop.

## 🚀 Features
- **ReAct Loop**: Custom-built reasoning loop capable of Thought -> Action -> Observation cycles.
- **Progressive Disclosure**: Loads specialized skills (like soil analysis, crop recommendation) only when the user's prompt requires it, preventing context rot.
- **Human-in-the-loop**: High-risk actions (like purchasing fertilizer with real money) are intercepted by a security gate requiring manual user approval, protecting against the *Confused Deputy* problem.
- **Rich CLI UI**: Beautifully formatted terminal interface using the `rich` library.

## 🛠️ Architecture
- `main.py`: Entry point with UI rendering.
- `core/agent.py`: The ReAct Loop implementation.
- `core/tools.py`: Tool Registry with `requires_approval` security flags.
- `core/adk.py`: Agent Development Kit for managing skills.
- `skills/`: Directory containing specialized expert skills (e.g., `agriculture_expert`).

## 📦 Installation

1. Clone this repository.
2. Install the requirements:
   ```bash
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the root directory and add your Gemini API Key:
   ```
   GEMINI_API_KEY=your_key_here
   ```
4. Run the agent:
   ```bash
   python main.py
   ```

## 🧪 Evaluation & Testing (Spec-Driven)
This project includes automated testing for the ReAct loop and safety mechanisms:
```bash
python -m unittest tests/test_agent.py
```

## 🎬 Demo
*(See the Kaggle writeup for the video demo)*
