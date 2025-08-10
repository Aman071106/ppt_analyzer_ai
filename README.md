# AI Presentation Deck Analyzer

This command-line tool leverages the **Gemini 2.5 Flash** multimodal model to analyze PowerPoint presentations and identify factual or logical inconsistencies across slides.

---

## **The Problem**

In high-stakes environments like consulting, accuracy is everything.
A single contradictory data point or conflicting claim in a client-facing presentation can undermine credibility.

Manually proofing large decks is **tedious**, **time-consuming**, and **prone to human error**.
This tool automates the process, acting as a **tireless AI analyst** to catch issues that a human might miss.

---

## **Our Approach: Why This Design?**

### **Why a Direct Python Script?**

While frameworks like **LangChain** or **LangGraph** are powerful for complex workflows, they add layers of abstraction.
For this specific, well-defined task, a direct Python script using the `google-generativeai` library is superior.

* **Maximum Control:** Fine-grained control over the prompt, data sent to the model, and output parsing.
* **Transparency:** Straightforward logic — easy to review and audit.
* **Simplicity & Reliability:** Minimal dependencies, fewer points of failure.

---
### **A Note on Large Decks and Context Windows**
A common concern with AI analysis is whether a large presentation will exceed the model's context window. We can estimate the token usage to show why this approach is robust.

* **Text Tokens**: An average slide with 150 words consumes roughly 200 tokens.

* **Image Tokens**: Each slide image adds a fixed cost of about 258 tokens.

* **Total**: A conservative estimate is ~500 tokens per slide.

For a 100-slide deck, the total token count would be approximately 50,000 tokens. For a 200-slide deck, it would be `100,000` tokens. Both of these are comfortably within the 1 million token context window of Gemini 2.5 Flash. This large capacity allows the tool to analyze even very large presentations in a single, `coherent pass` without needing to chunk the data, which is critical for finding `cross-slide inconsistencies`.

### **Why Multimodal Analysis?**

Presentations are a **mix of text and visuals**.
Relying on text extraction alone is insufficient, as key data often exists in **charts, diagrams, and tables**.

This tool extracts:

* **Textual Content:** Using `python-pptx` to pull text from shapes, tables, and speaker notes.
* **Visual Content:** Using `Pillow` to load slide images.

Feeding **both text and images** to the model provides **full slide context** for more accurate analysis.

---

### **Why Gemini 2.5 Flash?**

Key advantages:

* **Large Context Window:** Processes an entire medium-to-large presentation in one pass.
* **Native Multimodality:** Integrates text and images seamlessly.
* **Performance:** Balances speed and reasoning for efficient analysis.

---

## **Features**

* ✅ **Comprehensive Inconsistency Detection** — conflicting data, contradictory claims, timeline mismatches.
* 🖼 **Multimodal Input** — text + slide images.
* 📄 **Structured JSON Output** — clean and machine-readable and language agnostic.
* 📊 **Clear Terminal Reporting** — human-friendly results with slide references.
* 🌍 **Generalizable** — works on any `.pptx` with matching slide images.

---

## **How to Use**

### **1. Prerequisites**

* Python **3.7+**
* A **Google API key** with Gemini API enabled.

### **2. Setup & Installation**

Clone the repository:

```bash
git clone https://github.com/Aman071106/ppt_analyzer_ai.git
cd ppt_analyzer_ai
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Set your API key:
**macOS / Linux**

```bash
export GOOGLE_API_KEY="YOUR_API_KEY_HERE"
```

**Windows (Command Prompt)**

```bash
set GOOGLE_API_KEY="YOUR_API_KEY_HERE"
```

### **3. Running the Analysis**

Run:

```bash
python ppt_analyzer.py path/to/your/presentation.pptx --image-folder path/to/your/images_folder/
```

**Important:** Slide images must be named sequentially:
`slide_1.png`, `slide_2.png`, `slide_3.png`, etc.

**Example:**

```bash
python ppt_analyzer.py sample_deck/presentation.pptx sample_deck/images/
```

---

## **Limitations & Future Improvements**

### **Limitations**

* **Image Quality:** Poor resolution or stylized fonts reduce OCR accuracy.
* **No Automated Imaging:** User must manually export slide images.

### **Future Improvements**

* 🔄 **Automated Slide-to-Image Conversion**
* 📊 **Confidence Scoring** for each finding
* 💬 **Interactive Mode** for follow-up queries

---
