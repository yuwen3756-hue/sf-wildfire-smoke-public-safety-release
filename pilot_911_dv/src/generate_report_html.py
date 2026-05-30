#!/usr/bin/env python3
"""
Compile report.md into a premium, interactive report.html page.
Uses the markdown package and applies a beautiful custom stylesheet.

Usage:
    python pilot_911_dv/src/generate_report_html.py
"""

from __future__ import annotations

import re
from pathlib import Path
import markdown

PROJECT_ROOT = Path(__file__).resolve().parents[1]
EXPERIMENT_DIR = PROJECT_ROOT / "experiments" / "sf_historical_smoke_recurrence_2017_2024"
MD_PATH = EXPERIMENT_DIR / "report.md"
HTML_PATH = EXPERIMENT_DIR / "report.html"

def compile_report_to_html():
    if not MD_PATH.exists():
        print(f"Error: {MD_PATH} not found.")
        return

    # Read markdown content
    md_content = MD_PATH.read_text(encoding="utf-8")

    # Clean Github alerts from markdown content so they parse nicely
    # E.g. > [!NOTE] -> <div class="alert note">
    alert_pattern = re.compile(r"^>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]", re.MULTILINE | re.IGNORECASE)
    
    # We will do some custom pre-processing on markdown for alerts
    lines = md_content.split("\n")
    processed_lines = []
    in_quote_block = False
    alert_type = ""
    
    for line in lines:
        match = alert_pattern.match(line)
        if match:
            in_quote_block = True
            alert_type = match.group(1).lower()
            processed_lines.append(f'<div class="alert alert-{alert_type}">')
            continue
        
        if in_quote_block:
            if line.startswith(">"):
                # Strip the leading '>'
                content = line[1:].strip()
                processed_lines.append(content)
                continue
            else:
                processed_lines.append("</div>\n")
                in_quote_block = False
        
        processed_lines.append(line)
        
    if in_quote_block:
        processed_lines.append("</div>\n")
        
    md_processed = "\n".join(processed_lines)

    # Convert markdown to html with standard extensions
    html_body = markdown.markdown(
        md_processed,
        extensions=[
            "fenced_code",
            "tables",
            "toc",
            "attr_list",
            "def_list"
        ]
    )

    # Wrap images with local path adjustments if needed
    # (Since report.html is in the same directory as report.md, relative image paths like 'plots/...' are correct)

    # Define html wrapper template
    html_template = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>SF Historical Smoke Recurrence Report</title>
  
  <!-- Premium Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
  
  <!-- MathJax -->
  <script>
  MathJax = {{
    tex: {{
      inlineMath: [['$', '$'], ['\\\\(', '\\\\)']],
      displayMath: [['$$', '$$'], ['\\\\[', '\\\\]']]
    }}
  }};
  </script>
  <script id="MathJax-script" async src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>

  <!-- Premium CSS styling -->
  <style>
    :root {{
      --bg-primary: #f8fafc;
      --bg-panel: #ffffff;
      --text-primary: #0f172a;
      --text-muted: #64748b;
      --accent: #2563eb;
      --accent-hover: #1d4ed8;
      --border: #e2e8f0;
      --table-header: #f1f5f9;
      --table-row-alt: #f8fafc;
      --shadow: 0 4px 6px -1px rgb(0 0 0 / 0.05), 0 2px 4px -2px rgb(0 0 0 / 0.05);
      --alert-note-bg: #eff6ff;
      --alert-note-border: #bfdbfe;
      --alert-note-text: #1e3a8a;
      --alert-warning-bg: #fffbeb;
      --alert-warning-border: #fde68a;
      --alert-warning-text: #78350f;
    }}
    
    [data-theme="dark"] {{
      --bg-primary: #0f172a;
      --bg-panel: #1e293b;
      --text-primary: #f8fafc;
      --text-muted: #94a3b8;
      --accent: #3b82f6;
      --accent-hover: #60a5fa;
      --border: #334155;
      --table-header: #1e293b;
      --table-row-alt: #0f172a;
      --shadow: 0 4px 6px -1px rgb(0 0 0 / 0.3), 0 2px 4px -2px rgb(0 0 0 / 0.3);
      --alert-note-bg: #1e3a8a30;
      --alert-note-border: #1d4ed8;
      --alert-note-text: #93c5fd;
      --alert-warning-bg: #78350f30;
      --alert-warning-border: #b45309;
      --alert-warning-text: #fde68a;
    }}
    
    * {{
      box-sizing: border-box;
      transition: background-color 0.3s ease, border-color 0.3s ease, color 0.3s ease;
    }}
    
    body {{
      margin: 0;
      padding: 0;
      background-color: var(--bg-primary);
      color: var(--text-primary);
      font-family: 'Inter', system-ui, -apple-system, sans-serif;
      line-height: 1.6;
      font-size: 16px;
    }}
    
    header {{
      background: linear-gradient(135deg, #1e3a8a, #0f172a);
      color: white;
      padding: 60px 40px 40px;
      text-align: left;
      position: relative;
    }}
    
    header h1 {{
      font-family: 'Outfit', sans-serif;
      font-size: 2.5rem;
      margin: 0 0 10px;
      font-weight: 800;
      letter-spacing: -0.025em;
    }}
    
    header p {{
      color: #93c5fd;
      margin: 0;
      font-size: 1.1rem;
      font-weight: 400;
      max-width: 800px;
    }}
    
    .theme-toggle {{
      position: absolute;
      top: 30px;
      right: 40px;
      background: rgba(255, 255, 255, 0.1);
      border: 1px solid rgba(255, 255, 255, 0.2);
      color: white;
      padding: 8px 16px;
      border-radius: 9999px;
      font-family: 'Outfit', sans-serif;
      font-weight: 500;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    
    .theme-toggle:hover {{
      background: rgba(255, 255, 255, 0.2);
    }}
    
    .container {{
      max-width: 1000px;
      margin: 40px auto 80px;
      padding: 0 20px;
    }}
    
    /* Document Elements */
    h1, h2, h3, h4 {{
      font-family: 'Outfit', sans-serif;
      font-weight: 700;
      margin-top: 1.8rem;
      margin-bottom: 0.8rem;
      letter-spacing: -0.02em;
    }}
    
    h1 {{ font-size: 2.2rem; border-bottom: 2px solid var(--border); padding-bottom: 8px; }}
    h2 {{ font-size: 1.8rem; border-bottom: 1px solid var(--border); padding-bottom: 6px; margin-top: 2.5rem; }}
    h3 {{ font-size: 1.4rem; }}
    h4 {{ font-size: 1.1rem; }}
    
    p {{
      margin: 0 0 1.2rem;
      color: var(--text-primary);
    }}
    
    hr {{
      border: 0;
      height: 1px;
      background: var(--border);
      margin: 40px 0;
    }}
    
    /* Code and Pre */
    code {{
      font-family: Consolas, Monaco, 'Andale Mono', monospace;
      background-color: var(--table-header);
      padding: 2px 6px;
      border-radius: 4px;
      font-size: 0.9em;
    }}
    
    pre {{
      background-color: #0f172a;
      color: #f8fafc;
      padding: 16px;
      border-radius: 8px;
      overflow-x: auto;
      margin: 1.5rem 0;
      border: 1px solid #1e293b;
    }}
    
    pre code {{
      background-color: transparent;
      padding: 0;
      color: inherit;
    }}
    
    /* Tables */
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 1.5rem 0;
      box-shadow: var(--shadow);
      border-radius: 8px;
      overflow: hidden;
      border: 1px solid var(--border);
    }}
    
    th, td {{
      padding: 12px 16px;
      text-align: left;
      border-bottom: 1px solid var(--border);
    }}
    
    th {{
      background-color: var(--table-header);
      font-weight: 600;
      color: var(--text-primary);
      text-transform: uppercase;
      font-size: 0.85rem;
      letter-spacing: 0.05em;
    }}
    
    tr:nth-child(even) {{
      background-color: var(--table-row-alt);
    }}
    
    /* Alerts styling */
    .alert {{
      padding: 16px;
      margin: 1.5rem 0;
      border-left: 4px solid;
      border-radius: 0 8px 8px 0;
    }}
    
    .alert-note, .alert-important {{
      background-color: var(--alert-note-bg);
      border-color: var(--alert-note-border);
      color: var(--alert-note-text);
    }}
    
    .alert-warning, .alert-caution {{
      background-color: var(--alert-warning-bg);
      border-color: var(--alert-warning-border);
      color: var(--alert-warning-text);
    }}
    
    /* Lists */
    ul, ol {{
      margin: 0 0 1.5rem;
      padding-left: 24px;
    }}
    
    li {{
      margin-bottom: 6px;
    }}
    
    /* Images and Figures */
    p img {{
      max-width: 100%;
      height: auto;
      display: block;
      margin: 1.5rem auto;
      border-radius: 8px;
      box-shadow: var(--shadow);
      border: 1px solid var(--border);
    }}
    
    /* Custom premium details styles */
    .toc {{
      background-color: var(--bg-panel);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 20px;
      margin-bottom: 30px;
      box-shadow: var(--shadow);
    }}
    
    .toc ul {{
      margin-bottom: 0;
    }}
    
    .toc-title {{
      font-family: 'Outfit', sans-serif;
      font-weight: 700;
      font-size: 1.1rem;
      margin-top: 0;
      margin-bottom: 12px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-muted);
    }}
    
    a {{
      color: var(--accent);
      text-decoration: none;
    }}
    
    a:hover {{
      color: var(--accent-hover);
      text-decoration: underline;
    }}
  </style>
</head>
<body>
  <header>
    <h1>SF Historical Wildfire Smoke Recurrence Report</h1>
    <p>Reproducible, audited analysis of reported computer-aided dispatch (CAD) emergency calls around historical wildfire-smoke events in San Francisco, CA (2017 - 2024).</p>
    <button class="theme-toggle" onclick="toggleTheme()">
      <span id="theme-icon">🌙</span> <span id="theme-text">Dark Mode</span>
    </button>
  </header>
  
  <div class="container">
    {html_body}
  </div>

  <script>
    function toggleTheme() {{
      const body = document.body;
      const currentTheme = body.getAttribute("data-theme");
      const icon = document.getElementById("theme-icon");
      const text = document.getElementById("theme-text");
      
      if (currentTheme === "dark") {{
        body.removeAttribute("data-theme");
        icon.innerText = "🌙";
        text.innerText = "Dark Mode";
        localStorage.setItem("theme", "light");
      }} else {{
        body.setAttribute("data-theme", "dark");
        icon.innerText = "☀️";
        text.innerText = "Light Mode";
        localStorage.setItem("theme", "dark");
      }}
    }}
    
    // Load theme on startup
    window.onload = function() {{
      const savedTheme = localStorage.getItem("theme");
      if (savedTheme === "dark") {{
        document.body.setAttribute("data-theme", "dark");
        document.getElementById("theme-icon").innerText = "☀️";
        document.getElementById("theme-text").innerText = "Light Mode";
      }}
    }}
  </script>
</body>
</html>
"""

    HTML_PATH.write_text(html_template, encoding="utf-8")
    print(f"Successfully generated HTML report at: {HTML_PATH}")

if __name__ == "__main__":
    compile_report_to_html()
