# Buddy - Quick Start Guide

Get up and running in 5 minutes!

## Installation

```bash
# 1. Navigate to the project directory
cd buddy

# 2. Install dependencies
pip install -r requirements.txt

# 3. Set up your API key
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY or ANTHROPIC_API_KEY

# 4. Run the application
streamlit run main.py
```

## First Time Usage

### Step 1: Upload Documents
1. Open the sidebar (left side)
2. Click "Browse files" under "Upload Technical Manuals"
3. Select your PDF manual(s)
4. Click "Process Documents"
5. Wait for "✅ Processed X documents" confirmation

### Step 2: Ask Questions
Simply type your question in the chat box at the bottom:

```
Example: "What is the battery life of the robot vacuum?"
```

### Step 3: View Sources
Click "📎 Sources" under each answer to see which document and page the information came from.

## Example Questions to Try

### Basic Queries
- "What are the technical specifications?"
- "Does it support WiFi?"
- "What is the warranty period?"

### Conversational Follow-ups
1. "Tell me about the door lock"
2. "Does it have a backup battery?" ← Remembers "it" = door lock
3. "What colors is it available in?" ← Still knows context

### Comparisons
- "How does Model A compare to Model B in terms of battery life?"
- "What are the differences between the Pro and Standard versions?"

### Multilingual
Ask in any language:
- Spanish: "¿Cuál es la duración de la batería?"
- Hindi: "बैटरी जीवन क्या है?"
- French: "Quelle est la durée de vie de la batterie?"

## Common Issues

**"Please set OPENAI_API_KEY or ANTHROPIC_API_KEY"**
→ Create a `.env` file with your API key

**Documents not loading**
→ Ensure PDFs are not password-protected

**Bot says "I cannot find..."**
→ This is expected! The bot only answers from uploaded documents

## Tips for Best Results

1. **Upload comprehensive manuals**: The more detailed your PDFs, the better the answers
2. **Ask specific questions**: Instead of "Tell me everything", ask "What is the power consumption?"
3. **Use follow-ups**: Take advantage of conversational memory for related questions
4. **Check sources**: Always verify the source page for critical sales information

## Need Help?

Check the full [README.md](README.md) for detailed documentation.

---

**Ready to demo? Upload your first manual and start asking questions!**
