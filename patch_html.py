import re
import os

html_path = r"c:\Users\admin\Agentpqart1\landing-page-gen\landing-template\index.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

# Hero subtext
content = re.sub(
    r'<p class="hero-sub">.*?</p>',
    r'<p class="hero-sub">\n        {{HERO_SUBTEXT}}\n      </p>',
    content,
    flags=re.DOTALL
)

# Method / How it works (3 cards)
# We will match the content inside method-grid and replace it.
method_replacement = """<div class="method-card">
          <span class="method-num">01</span>
          <div class="method-rule"></div>
          <h3 class="method-card-title">{{FEATURE_1_TITLE}}</h3>
          <p class="method-card-body">{{FEATURE_1_DESC}}</p>
        </div>
        <div class="method-card">
          <span class="method-num">02</span>
          <div class="method-rule"></div>
          <h3 class="method-card-title">{{FEATURE_2_TITLE}}</h3>
          <p class="method-card-body">{{FEATURE_2_DESC}}</p>
        </div>
        <div class="method-card">
          <span class="method-num">03</span>
          <div class="method-rule"></div>
          <h3 class="method-card-title">{{FEATURE_3_TITLE}}</h3>
          <p class="method-card-body">{{FEATURE_3_DESC}}</p>
        </div>"""

content = re.sub(
    r'(<div class="method-grid">)(.*?)(</div>\s*</div>\s*</section>)',
    lambda m: f"{m.group(1)}\n        {method_replacement}\n      {m.group(3)}",
    content,
    flags=re.DOTALL
)


# Use Cases (5 cards)
use_cases_replacement = ""
for i in range(1, 6):
    use_cases_replacement += f"""      <div class="case-card">
        <div class="case-card-top">
          <span class="case-tag">{{{{USE_CASE_{i}_TAG1}}}}</span>
          <span class="case-tag">{{{{USE_CASE_{i}_TAG2}}}}</span>
        </div>
        <h3 class="case-card-title">{{{{USE_CASE_{i}_TITLE}}}}</h3>
        <p class="case-card-stat">{{{{USE_CASE_{i}_STAT}}}}</p>
        <div class="case-rule"></div>
        <p class="case-card-body">{{{{USE_CASE_{i}_DESC}}}}</p>
        <span class="case-link">Learn more →</span>
      </div>\n"""
use_cases_replacement = use_cases_replacement.rstrip("\n")

content = re.sub(
    r'(<div class="case-strip" id="case-strip">)(.*?)(</div>\s*</section>)',
    lambda m: f"{m.group(1)}\n{use_cases_replacement}\n    {m.group(3)}",
    content,
    flags=re.DOTALL
)

# FAQ (6 items)
faq_replacement = ""
for i in range(1, 7):
    faq_replacement += f"""        <div class="faq-item" id="faq-{i}">
          <button class="faq-question" aria-expanded="false" aria-controls="faq-{i}-answer">
            <span>{{{{FAQ_{i}_Q}}}}</span>
            <span class="faq-icon">+</span>
          </button>
          <div class="faq-answer" id="faq-{i}-answer">
            <p>{{{{FAQ_{i}_A}}}}</p>
          </div>
        </div>\n"""
faq_replacement = faq_replacement.rstrip("\n")

content = re.sub(
    r'(<div class="faq-list">)(.*?)(</div>\s*</div>\s*</section>)',
    lambda m: f"{m.group(1)}\n{faq_replacement}\n      {m.group(3)}",
    content,
    flags=re.DOTALL
)

# Testimonial (close-left)
testimonial_replacement = """<div class="close-rule"></div>
        <blockquote class="close-quote">
          "{{TESTIMONIAL_QUOTE}}"
        </blockquote>
        <div class="close-attribution">
          <span class="close-name">{{TESTIMONIAL_AUTHOR}}</span>
          <span class="close-role">{{TESTIMONIAL_ROLE}}</span>
        </div>"""

content = re.sub(
    r'(<div class="close-left">)(.*?)(</div>\s*<div class="close-right">)',
    lambda m: f"{m.group(1)}\n        {testimonial_replacement}\n      {m.group(3)}",
    content,
    flags=re.DOTALL
)

with open(html_path, "w", encoding="utf-8") as f:
    f.write(content)

print("Updated index.html")
