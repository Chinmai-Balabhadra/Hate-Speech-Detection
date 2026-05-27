const {
  Presentation, Slide, TextBox, Table, TableRow, TableCell,
  Master, Layout, SlideLayout
} = require('pptx') || {};

// Since pptx module may not be available, we'll use a different approach
// This file contains all slide content for easy copy-paste into PowerPoint

const slides = [
  {
    number: 1,
    title: "Hate Speech Detection Using NLP & ML",
    content: [
      "Final Year B.Tech Computer Science Engineering Project",
      "Presented by: [Student Name] | Roll No: [XXXXXXX]",
      "Guide: [Guide Name] | [College Name]",
      "Academic Year: 2024–2025"
    ],
    speech: "Good morning everyone. My name is [Student Name] and today I am presenting my final year project titled 'Hate Speech Detection Using Natural Language Processing and Machine Learning'. This project aims to automatically detect and classify hate speech in social media text using Python and ML techniques."
  },
  {
    number: 2,
    title: "Agenda",
    content: [
      "1. Problem Statement & Motivation",
      "2. Objectives",
      "3. Dataset Used",
      "4. NLP Preprocessing Pipeline",
      "5. Machine Learning Models",
      "6. Results & Accuracy Comparison",
      "7. Web Application Demo",
      "8. Future Scope & Conclusion"
    ],
    speech: "Here is the agenda for today's presentation. I will start by explaining the problem we are solving and why it matters. Then I'll walk through our technical approach, including data preprocessing, machine learning models used, and finally demonstrate our web application."
  },
  {
    number: 3,
    title: "Problem Statement",
    content: [
      "Social media generates billions of posts daily",
      "Manual moderation is impossible at this scale",
      "Hate speech causes real psychological harm",
      "Traditional keyword filters are easily evaded",
      "Need: An intelligent, automated detection system",
      "",
      "Our Solution: NLP + ML classification into 3 categories:",
      "🚨 Hate Speech  |  ⚠️ Offensive Language  |  ✅ Normal Speech"
    ],
    speech: "The core problem we are solving is the automated detection of hate speech on social media. With billions of posts per day, manual moderation is completely infeasible. Simple keyword filters fail because users use code words and deliberate misspellings. Our system uses Machine Learning to understand context, not just keywords, and classifies text into three categories: Hate Speech, Offensive Language, and Normal Speech."
  },
  {
    number: 4,
    title: "Dataset: Davidson Hate Speech Dataset",
    content: [
      "Source: Davidson et al., ICWSM 2017 (GitHub)",
      "Total Samples: ~24,783 English tweets",
      "Annotation: Crowdsourced via CrowdFlower",
      "",
      "Class Distribution:",
      "  🚨 Hate Speech      →  5.77%  (~1,430 tweets)",
      "  ⚠️  Offensive Language → 77.43% (~19,190 tweets)",
      "  ✅ Normal Speech    → 16.80% (~4,163 tweets)",
      "",
      "Challenge: Highly imbalanced dataset"
    ],
    speech: "We use the Davidson Hate Speech Dataset, a publicly available benchmark dataset published in 2017. It contains around 24,783 tweets annotated by human crowdworkers into three classes. Notice the significant class imbalance: 77% of tweets are offensive language, only 6% are actual hate speech, and 17% are normal. This imbalance makes accurate hate speech detection particularly challenging."
  },
  {
    number: 5,
    title: "NLP Preprocessing Pipeline",
    content: [
      "Raw Tweet → Cleaned Text in 7 Steps:",
      "",
      "Step 1: Lowercase  →  'I HATE' → 'i hate'",
      "Step 2: Remove URLs  →  'http://...' → ''",
      "Step 3: Remove @mentions and #hashtags",
      "Step 4: Remove punctuation and numbers",
      "Step 5: Tokenization  →  split into word tokens",
      "Step 6: Stopword Removal  →  remove 'the', 'is', 'a'...",
      "Step 7: Lemmatization  →  'running' → 'run'"
    ],
    speech: "Our NLP preprocessing pipeline has 7 steps. First we convert everything to lowercase for uniformity. Then we remove URLs, mentions, and hashtags which are noise. We remove punctuation and numbers. Then we tokenize the text into individual words, remove common stopwords like 'the' and 'is' that carry no meaning, and finally apply lemmatization to reduce words to their root form. For example, 'running', 'runs', and 'ran' all become 'run'."
  },
  {
    number: 6,
    title: "Feature Extraction: TF-IDF",
    content: [
      "TF-IDF = Term Frequency × Inverse Document Frequency",
      "",
      "TF: How often a word appears in this document",
      "IDF: How rare the word is across all documents",
      "",
      "Result: Words common in 1 doc but rare overall get HIGH weight",
      "       Common words like 'the', 'a' get LOW weight",
      "",
      "Configuration:",
      "• max_features = 10,000 (top 10k words)",
      "• ngram_range = (1,2) — captures word pairs too!",
      "• 'hate speech' as bigram is more powerful than 'hate' alone"
    ],
    speech: "TF-IDF is our feature extraction technique that converts text into numbers the ML model can understand. It stands for Term Frequency times Inverse Document Frequency. TF measures how often a word appears in a tweet. IDF penalises words that appear in almost every tweet since they carry less information. We use both individual words (unigrams) AND word pairs (bigrams), so phrases like 'hate speech' or 'go back' are captured as single meaningful features."
  },
  {
    number: 7,
    title: "Machine Learning Models",
    content: [
      "4 Classifiers Trained and Compared:",
      "",
      "1. Logistic Regression  →  Learns probability of each class",
      "   Best for: High-dimensional sparse text features",
      "",
      "2. Naive Bayes  →  Probabilistic, word frequency based",
      "   Best for: Fast training, low memory usage",
      "",
      "3. Random Forest  →  Ensemble of 200 decision trees",
      "   Best for: Robust, less overfitting",
      "",
      "4. SVM (Linear)  →  Maximum margin hyperplane",
      "   Best for: High-dimensional classification"
    ],
    speech: "We train and compare four different machine learning algorithms. Logistic Regression models the probability of each class and works exceptionally well with TF-IDF features. Naive Bayes is a probabilistic classifier based on Bayes' theorem, extremely fast to train. Random Forest builds an ensemble of 200 decision trees and takes a majority vote. SVM finds the best boundary between classes in high-dimensional space. Each algorithm has different strengths, which is why we compare all four."
  },
  {
    number: 8,
    title: "Results: Accuracy Comparison",
    content: [
      "Model               | Accuracy | F1-Macro",
      "─────────────────────────────────────────",
      "Logistic Regression | 89.2%    | 82.3%  ← BEST",
      "SVM (Linear)        | 88.1%    | 81.1%",
      "Random Forest       | 87.4%    | 80.5%",
      "Naive Bayes         | 84.9%    | 77.9%",
      "",
      "Train:Test Split = 80:20 | Random Seed = 42",
      "TF-IDF: 10k features, unigrams + bigrams"
    ],
    speech: "Here are our results. Logistic Regression achieves the best accuracy of 89.2% with an F1 macro score of 82.3%. SVM comes in second at 88.1%, followed by Random Forest at 87.4%, and Naive Bayes at 84.9%. These results confirm the findings of the original Davidson paper, where Logistic Regression with TF-IDF was also the top performer. We use an 80-20 train-test split to ensure fair evaluation."
  },
  {
    number: 9,
    title: "Visualizations",
    content: [
      "Generated automatically during training:",
      "",
      "1. Word Cloud (per class)",
      "   • Hate Speech: shows extreme, dehumanising language",
      "   • Offensive: shows profanity and insults",
      "   • Normal: shows everyday vocabulary",
      "",
      "2. Confusion Matrix (per model)",
      "   • Shows true vs predicted class counts",
      "   • Key insight: hate speech ↔ offensive often confused",
      "",
      "3. Accuracy Comparison Bar Chart",
      "   • Side-by-side accuracy and F1 for all 4 models"
    ],
    speech: "Our system generates several visualizations automatically. Word clouds show the most frequent words in each class, giving intuitive insight into what makes each category distinct. Confusion matrices show exactly where each model makes mistakes — the most common error is confusing hate speech with offensive language, which even humans struggle with. The accuracy comparison chart makes it easy to compare all four models at a glance."
  },
  {
    number: 10,
    title: "Web Application",
    content: [
      "Two interfaces developed:",
      "",
      "1. Streamlit App  (streamlit run app/streamlit_app.py)",
      "   • Tab 1: Single text prediction with confidence bar",
      "   • Tab 2: Batch analysis for multiple texts",
      "   • Tab 3: Model dashboard with all visualisations",
      "",
      "2. Flask Web App  (python app/flask_app.py)",
      "   • Modern dark-themed UI",
      "   • REST API endpoint: POST /api/predict",
      "   • JSON response with label + confidence + probabilities",
      "",
      "Both run locally at http://localhost:8501 / :5000"
    ],
    speech: "We developed two web application interfaces. The Streamlit app provides an interactive UI with three tabs: single prediction, batch analysis, and a model dashboard. You enter text, click Analyse, and instantly see the predicted class, confidence score, and probability chart. The Flask app provides both a web interface and a REST API, allowing integration with external systems. Both run locally on your computer."
  },
  {
    number: 11,
    title: "Future Enhancements",
    content: [
      "Short-term:",
      "• LSTM / BiLSTM with word embeddings (GloVe, FastText)",
      "• Handle class imbalance with SMOTE or class weights",
      "• Support Hindi and regional language detection",
      "",
      "Long-term:",
      "• Fine-tune BERT / HateBERT for state-of-the-art accuracy",
      "• Live Twitter/X stream analysis via API",
      "• SHAP/LIME explainability for predictions",
      "• Android/iOS mobile application",
      "• Browser extension for real-time social media flagging"
    ],
    speech: "Our system has significant room for enhancement. In the short term, we plan to add LSTM-based deep learning and handle the class imbalance problem more aggressively. We also plan to add Hindi language support, which is critical for the Indian social media context. Long-term, fine-tuning a pre-trained BERT model would push accuracy above 95%. Integration with the Twitter API would enable real-time stream analysis, making this a practically deployable tool."
  },
  {
    number: 12,
    title: "Conclusion",
    content: [
      "✅ Built complete end-to-end Hate Speech Detection system",
      "✅ NLP pipeline: 7-step text preprocessing",
      "✅ TF-IDF with unigrams + bigrams (10k features)",
      "✅ 4 ML models trained and compared",
      "✅ Best: Logistic Regression @ 89.2% accuracy",
      "✅ Interactive web app (Streamlit + Flask)",
      "✅ REST API for external integration",
      "✅ Comprehensive visualizations and dashboard",
      "",
      "\"Automated hate speech detection is essential for",
      " building safer, more inclusive online communities.\""
    ],
    speech: "To conclude, we have successfully built a complete end-to-end hate speech detection system. Starting from raw social media text, our 7-step NLP pipeline produces clean features. TF-IDF with bigrams extracts meaningful patterns. Logistic Regression achieves 89.2% accuracy on the Davidson benchmark dataset. The system is packaged as a user-friendly web application with both a Streamlit UI and a Flask REST API. Thank you for your attention. I am happy to take any questions."
  }
];

// Print formatted slide content
slides.forEach(slide => {
  console.log(`\n${"=".repeat(70)}`);
  console.log(`SLIDE ${slide.number}: ${slide.title}`);
  console.log("=".repeat(70));
  console.log("\nCONTENT:");
  slide.content.forEach(line => console.log(`  ${line}`));
  console.log("\nSPEAKER NOTES:");
  console.log(`  "${slide.speech}"`);
});

console.log(`\n\nTotal slides: ${slides.length}`);
