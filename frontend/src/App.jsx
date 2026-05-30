import { useState } from "react";
import axios from "axios";
import Editor from "@monaco-editor/react";
import ReactMarkdown from "react-markdown";
import { 
  Code, 
  Search, 
  BookOpen, 
  ArrowLeft, 
  Sparkles, 
  Zap, 
  Target,
  Star,
  ChevronRight,
  Play,
  Copy,
  Check,
  Terminal
} from "lucide-react";

// Sample code for quick testing
const SAMPLE_CODE = `# Welcome to PyReview!
# Paste your Python code here and click Analyze

def calculate_factorial(n):
    if n < 0:
        return "Error: Negative numbers not allowed"
    elif n == 0:
        return 1
    else:
        return n * calculate_factorial(n-1)

print(calculate_factorial(5))
`;

export default function App() {
  const [page, setPage] = useState("home");
  const [code, setCode] = useState(SAMPLE_CODE);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState("output");
  const [copied, setCopied] = useState(false);
  const [copiedPractice, setCopiedPractice] = useState(false);

  // Get practice code (optimized/corrected code)
  const getPracticeCode = () => {
    if (result?.practice_code) {
      // Extract just the code part from code block
      const match = result.practice_code.match(/```python\n([\s\S]*?)```/);
      return match ? match[1].trim() : result.practice_code;
    }
    return "";
  };

  const copyPracticeCode = async () => {
    const code = getPracticeCode();
    if (code) {
      await navigator.clipboard.writeText(code);
      setCopiedPractice(true);
      setTimeout(() => setCopiedPractice(false), 2000);
    }
  };

  // Get corrected code from new response format
  const getCorrectedCode = () => {
    if (result?.corrected_code) return result.corrected_code;
    // Fallback: try to extract from explanation
    if (result?.error_explanation) {
      const match = result.error_explanation.match(/```python\n([\s\S]*?)```/);
      return match ? match[1].trim() : "";
    }
    return "";
  };

  const correctedCode = getCorrectedCode();

  const copyCorrectedCode = async () => {
    if (correctedCode) {
      await navigator.clipboard.writeText(correctedCode);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const analyzeCode = async () => {
    if (!code.trim()) {
      alert("Please enter some code to analyze");
      return;
    }
    
    setLoading(true);
    setActiveTab("output"); // Switch to output tab by default
    try {
      const res = await axios.post("http://localhost:8000/analyze", {
        code,
        language: "python",
      });
      setResult(res.data);
    } catch (error) {
      console.error("Analysis error:", error);
      setResult({
        static_errors: "Connection error. Make sure the backend is running on port 8000.",
        execution_output: "",
        runtime_error: null,
        line_explanations: [],
        error_explanation: "Could not connect to the analysis server.",
        corrected_code: null,
        learning_suggestions: ["Please check if the FastAPI backend is running."],
        score: 0,
        level: "Unknown"
      });
    }
    setLoading(false);
  };

  // Render line-by-line explanations
  const renderLineExplanations = () => {
    if (!result?.line_explanations || result.line_explanations.length === 0) {
      return "No line-by-line explanations available.";
    }
    
    return result.line_explanations.map((item, index) => (
      <div key={index} className="mb-3 p-3 bg-white rounded-lg border border-gray-200">
        <div className="flex items-center gap-2 mb-1">
          <span className="bg-green-100 text-green-600 px-2 py-0.5 rounded text-xs font-mono">
            Line {item.line_number}
          </span>
          <code className="text-gray-800 font-mono text-sm">{item.code}</code>
        </div>
        <p className="text-gray-600 text-sm">{item.explanation}</p>
      </div>
    ));
  };

  // Render error explanation
  const renderErrorExplanation = () => {
    if (!result?.error_explanation) return null;
    return (
      <div className="mt-4 p-4 bg-red-50 rounded-lg border border-red-200">
        <h4 className="font-semibold text-red-700 mb-2">Error Explanation</h4>
        <div className="prose prose-sm max-w-none text-gray-700">
          <ReactMarkdown>{result.error_explanation}</ReactMarkdown>
        </div>
      </div>
    );
  };

  // Render <suggestions>p</suggestions>
  const renderSuggestions = () => {
    if (!result?.learning_suggestions || result.learning_suggestions.length === 0) {
      return "No suggestions available.";
    }
    
    return (
      <ul className="space-y-2">
        {result.learning_suggestions.map((suggestion, index) => (
          <li key={index} className="flex items-start gap-2">
            <Star size={16} className="text-green-500 mt-0.5 flex-shrink-0" />
            <span className="text-gray-700">{suggestion}</span>
          </li>
        ))}
      </ul>
    );
  };

  const AnalyzerPage = () => (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="flex items-center justify-between px-6 py-4 bg-white border-b border-gray-200">
        <button
          onClick={() => setPage("home")}
          className="flex items-center gap-2 text-gray-600 hover:text-green-500 transition-colors"
        >
          <ArrowLeft size={20} />
          <span>Back</span>
        </button>
        <h1 className="text-xl font-bold">
          <span className="text-green-500">&lt;/&gt;</span> PyReview
        </h1>
        <div className="w-16" /> {/* Spacer for centering */}
      </div>

      {/* Main Content */}
      <div className="flex h-[calc(100vh-73px)]">
        {/* Code Editor */}
        <div className="w-1/2 p-4">
          <div className="h-full bg-gray-900 rounded-2xl overflow-hidden shadow-xl">
            <div className="flex items-center gap-2 px-4 py-3 bg-gray-800 border-b border-gray-700">
              <div className="flex gap-2">
                <div className="w-3 h-3 rounded-full bg-red-500" />
                <div className="w-3 h-3 rounded-full bg-yellow-500" />
                <div className="w-3 h-3 rounded-full bg-green-500" />
              </div>
              <span className="ml-4 text-gray-400 text-sm">main.py</span>
            </div>
            <Editor
              height="calc(100% - 48px)"
              theme="vs-dark"
              defaultLanguage="python"
              value={code}
              onChange={(value) => setCode(value || "")}
              options={{
                minimap: { enabled: false },
                fontSize: 14,
                lineNumbers: "on",
                scrollBeyondLastLine: false,
                automaticLayout: true,
                padding: { top: 16 },
              }}
            />
          </div>
        </div>

        {/* Results Panel */}
        <div className="w-1/2 p-4 bg-white">
          <div className="h-full flex flex-col">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold text-gray-800">Analysis Results</h2>
              <button
                onClick={analyzeCode}
                disabled={loading}
                className="bg-gradient-green hover:opacity-90 text-white px-6 py-2 rounded-full font-medium flex items-center gap-2 transition-all disabled:opacity-50"
              >
                {loading ? (
                  <>
                    <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                    Analyzing...
                  </>
                ) : (
                  <>
                    <Sparkles size={18} />
                    Analyze Code
                  </>
                )}
              </button>
            </div>

            {!result && (
              <div className="flex-1 flex items-center justify-center text-gray-400">
                <div className="text-center">
                  <Code size={48} className="mx-auto mb-4 opacity-30" />
                  <p>Paste Python code and click Analyze</p>
                </div>
              </div>
            )}

            {result && (
              <div className="flex-1 overflow-auto">
                {/* Tabs */}
                <div className="flex gap-2 mb-4 border-b border-gray-200 pb-2">
                  {[
                    { id: "output", label: "Output", icon: Terminal },
                    { id: "errors", label: "Errors", icon: Code },
                    { id: "explanation", label: "Explanation", icon: BookOpen },
                    { id: "suggestions", label: "Suggestions", icon: Star },
                  ].map((tab) => (
                    <button
                      key={tab.id}
                      onClick={() => setActiveTab(tab.id)}
                      className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all ${
                        activeTab === tab.id
                          ? "bg-green-100 text-green-600"
                          : "text-gray-500 hover:bg-gray-100"
                      }`}
                    >
                      <tab.icon size={16} />
                      {tab.label}
                    </button>
                  ))}
                </div>

                {/* Tab Content */}
                <div className="space-y-4">
                  {/* OUTPUT TAB - Shows execution output */}
                  {activeTab === "output" && (
                    <div className="bg-gray-50 rounded-xl p-4">
                      <h3 className="font-semibold text-gray-700 mb-2 flex items-center gap-2">
                        <Terminal size={16} className="text-green-500" />
                        Program Output
                      </h3>
                      {result.execution_output ? (
                        <pre className="text-sm text-green-600 bg-green-50 p-3 rounded-lg font-mono whitespace-pre-wrap">
                          {result.execution_output}
                        </pre>
                      ) : (
                        <p className="text-gray-500">No output</p>
                      )}
                      
                      {/* Show runtime error in output tab if present */}
                      {result.runtime_error && (
                        <div className="mt-4 p-3 bg-red-50 rounded-lg border border-red-200">
                          <h4 className="font-semibold text-red-700 mb-1">Runtime Error</h4>
                          <pre className="text-sm text-red-600 font-mono">
                            {result.error_type}: {result.runtime_error}
                          </pre>
                        </div>
                      )}
                    </div>
                  )}

                  {/* ERRORS TAB - Shows static analysis and runtime errors */}
                  {activeTab === "errors" && (
                    <div className="bg-gray-50 rounded-xl p-4">
                      <h3 className="font-semibold text-gray-700 mb-2 flex items-center gap-2">
                        <Code size={16} className="text-green-500" />
                        Static Analysis (Pylint)
                      </h3>
                      <pre className="text-sm text-gray-600 whitespace-pre-wrap font-mono">
                        {result.static_errors || "No static errors found! 🎉"}
                      </pre>
                      
                      {/* Show runtime error in errors tab if present */}
                      {result.runtime_error && (
                        <div className="mt-4 p-3 bg-red-50 rounded-lg border border-red-200">
                          <h4 className="font-semibold text-red-700 mb-1">Runtime Error</h4>
                          <pre className="text-sm text-red-600 font-mono">
                            {result.error_type}: {result.runtime_error}
                          </pre>
                        </div>
                      )}
                    </div>
                  )}

                  {/* EXPLANATION TAB - Shows line-by-line explanations */}
                  {activeTab === "explanation" && (
                    <div className="bg-gray-50 rounded-xl p-4">
                      <div className="flex items-center justify-between mb-2">
                        <h3 className="font-semibold text-gray-700 flex items-center gap-2">
                          <BookOpen size={16} className="text-green-500" />
                          Line-by-Line Explanation
                        </h3>
                        {correctedCode && (
                          <button
                            onClick={copyCorrectedCode}
                            className="flex items-center gap-1 text-xs bg-green-100 text-green-600 px-2 py-1 rounded-lg hover:bg-green-200 transition-colors"
                          >
                            {copied ? <Check size={14} /> : <Copy size={14} />}
                            {copied ? "Copied!" : "Copy Fixed Code"}
                          </button>
                        )}
                      </div>
                      
                      {/* Line-by-line explanations */}
                      <div className="mb-4">
                        {renderLineExplanations()}
                      </div>
                      
                      {/* Error explanation if present */}
                      {renderErrorExplanation()}
                      
                      {/* Show corrected code if present */}
                      {correctedCode && (
                        <div className="mt-4 p-3 bg-green-50 rounded-lg border border-green-200">
                          <h4 className="font-semibold text-green-700 mb-2">Corrected Code</h4>
                          <pre className="text-sm text-gray-800 font-mono whitespace-pre-wrap">
                            {correctedCode}
                          </pre>
                        </div>
                      )}
                    </div>
                  )}

                  {/* SUGGESTIONS TAB - Shows learning suggestions */}
                  {activeTab === "suggestions" && (
                    <div className="bg-gray-50 rounded-xl p-4">
                      <h3 className="font-semibold text-gray-700 mb-2 flex items-center gap-2">
                        <Star size={16} className="text-green-500" />
                        Learning Suggestions
                      </h3>
                      {renderSuggestions()}
                      
                      {/* Practice Code (Optimized/Corrected) */}
                      {result.practice_code && (
                        <div className="mt-4 p-3 bg-blue-50 rounded-lg border border-blue-200">
                          <div className="flex items-center justify-between mb-2">
                            <h4 className="font-semibold text-blue-700">Optimized Code</h4>
                            <button
                              onClick={copyPracticeCode}
                              className="flex items-center gap-1 text-xs bg-blue-100 text-blue-600 px-2 py-1 rounded-lg hover:bg-blue-200 transition-colors"
                            >
                              {copiedPractice ? <Check size={14} /> : <Copy size={14} />}
                              {copiedPractice ? "Copied!" : "Copy"}
                            </button>
                          </div>
                          <pre className="text-sm text-gray-800 font-mono whitespace-pre-wrap">
                            {result.practice_code}
                          </pre>
                        </div>
                      )}
                    </div>
                  )}
                </div>

                {/* Score Card */}
                <div className="mt-6 bg-gradient-to-r from-green-500 to-green-400 rounded-xl p-4 text-white">
                  <div className="flex items-center justify-between">
                    <div>
                      <p className="text-sm opacity-80">Code Score</p>
                      <p className="text-3xl font-bold">{result.score || 0}/100</p>
                    </div>
                    <div className="text-right">
                      <p className="text-sm opacity-80">Level</p>
                      <p className="text-xl font-semibold">{result.level || "Beginner"}</p>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );

  const LandingPage = () => (
    <div className="min-h-screen bg-gray-50">
      {/* Navigation */}
      <nav className="flex items-center justify-between px-8 py-6">
        <h1 className="text-2xl font-bold">
          <span className="text-green-500">&lt;/&gt;</span> PyReview
        </h1>
        <button
          onClick={() => setPage("analyzer")}
          className="bg-green-500 hover:bg-green-600 text-white px-6 py-2.5 rounded-full font-medium transition-all hover:shadow-lg hover:shadow-green-200"
        >
          Open Analyzer
        </button>
      </nav>

      {/* Hero Section */}
      <section className="text-center px-8 py-20 max-w-5xl mx-auto">
        <div className="inline-flex items-center gap-2 bg-green-100 text-green-600 px-4 py-1.5 rounded-full text-sm font-medium mb-8">
          <Sparkles size={16} />
          AI-Powered Code Review
        </div>
        
        <h2 className="text-6xl font-bold text-gray-800 leading-tight">
          Write Python.
          <br />
          <span className="text-gradient">Learn from mistakes.</span>
        </h2>

        <p className="mt-6 text-gray-600 text-xl max-w-2xl mx-auto leading-relaxed">
          An intelligent system that analyzes your Python code and explains
          errors in plain English. Perfect for beginners learning to code.
        </p>

        <button
          onClick={() => setPage("analyzer")}
          className="mt-10 bg-gradient-green hover:opacity-90 text-white px-10 py-4 rounded-full text-lg font-medium flex items-center gap-3 mx-auto transition-all hover:shadow-xl hover:shadow-green-200 hover:scale-105"
        >
          <Play size={20} />
          Start Reviewing Code
          <ChevronRight size={20} />
        </button>

        {/* Stats */}
        <div className="flex justify-center gap-16 mt-16">
          {[
            { label: "Errors Detected", value: "10K+" },
            { label: "Code Analyzed", value: "50K+" },
            { label: "Happy Learners", value: "95%" },
          ].map((stat) => (
            <div key={stat.label} className="text-center">
              <p className="text-3xl font-bold text-green-500">{stat.value}</p>
              <p className="text-gray-500">{stat.label}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How It Works */}
      <section className="px-8 py-20 max-w-6xl mx-auto">
        <h3 className="text-center text-3xl font-bold text-gray-800 mb-4">
          How It Works
        </h3>
        <p className="text-center text-gray-500 mb-12 max-w-xl mx-auto">
          Get instant feedback on your Python code in three simple steps
        </p>

        <div className="grid grid-cols-3 gap-8">
          {[
            {
              icon: Code,
              title: "Paste Your Code",
              description: "Write or paste your Python code into our editor. Supports all standard Python syntax.",
              color: "bg-green-100 text-green-500",
            },
            {
              icon: Search,
              title: "Instant Analysis",
              description: "Our AI analyzes your code for syntax errors, logic issues, and best practices.",
              color: "bg-purple-100 text-purple-500",
            },
            {
              icon: BookOpen,
              title: "Learn & Improve",
              description: "Get beginner-friendly explanations and suggestions to improve your coding skills.",
              color: "bg-blue-100 text-blue-500",
            },
          ].map((step, index) => (
            <div
              key={step.title}
              className="bg-white p-8 rounded-2xl shadow-sm hover:shadow-xl transition-all hover:-translate-y-1 border border-gray-100"
            >
              <div className={`w-14 h-14 ${step.color} rounded-xl flex items-center justify-center mb-6`}>
                <step.icon size={28} />
              </div>
              <div className="text-green-500 font-bold text-sm mb-2">Step {index + 1}</div>
              <h4 className="font-bold text-xl text-gray-800 mb-3">{step.title}</h4>
              <p className="text-gray-500 leading-relaxed">{step.description}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Features */}
      <section className="px-8 py-20 bg-white">
        <div className="max-w-6xl mx-auto">
          <h3 className="text-center text-3xl font-bold text-gray-800 mb-12">
            Why Choose PyReview?
          </h3>

          <div className="grid grid-cols-2 gap-8">
            {[
              {
                icon: Zap,
                title: "Lightning Fast",
                description: "Get analysis results in seconds, not minutes",
              },
              {
                icon: Target,
                title: "Beginner Friendly",
                description: "Explanations tailored for new programmers",
              },
              {
                icon: BookOpen,
                title: "Learn Best Practices",
                description: "Discover Pythonic ways to write code",
              },
              {
                icon: Star,
                title: "Score Your Code",
                description: "Track your progress with quality scores",
              },
            ].map((feature) => (
              <div
                key={feature.title}
                className="flex items-start gap-4 p-6 rounded-xl hover:bg-green-50 transition-colors"
              >
                <div className="w-12 h-12 bg-green-100 text-green-500 rounded-lg flex items-center justify-center flex-shrink-0">
                  <feature.icon size={24} />
                </div>
                <div>
                  <h4 className="font-semibold text-gray-800">{feature.title}</h4>
                  <p className="text-gray-500 text-sm mt-1">{feature.description}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="px-8 py-20 bg-gradient-to-br from-green-500 to-green-600">
        <div className="text-center text-white">
          <h3 className="text-3xl font-bold mb-4">
            Ready to Improve Your Code?
          </h3>
          <p className="text-green-100 text-lg mb-8 max-w-xl mx-auto">
            Join thousands of learners who have improved their Python skills with PyReview
          </p>
          <button
            onClick={() => setPage("analyzer")}
            className="bg-white text-green-500 px-10 py-4 rounded-full text-lg font-semibold hover:shadow-xl transition-all hover:scale-105"
          >
            Get Started Now →
          </button>
        </div>
      </section>

      {/* Footer */}
      <footer className="px-8 py-8 text-center text-gray-400 text-sm">
        <p>© 2024 PyReview - AI-Powered Code Tutor</p>
      </footer>
    </div>
  );

  return page === "analyzer" ? <AnalyzerPage /> : <LandingPage />;
}
