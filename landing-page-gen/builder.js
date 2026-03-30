const fs = require("fs");
const path = require("path");
const { execSync } = require("child_process");

// ============================================================
// Micro-SaaS Landing Page Generator (M4 Builder)
// ============================================================
// Usage:
//   node builder.js "C:\path\to\m4_page_content.json"
// ============================================================

const jsonPath = process.argv[2];

if (!jsonPath || !fs.existsSync(jsonPath)) {
    console.error("❌ Missing or invalid JSON path.");
    console.error("Usage: node builder.js \"C:\\path\\to\\m4_page_content.json\"");
    process.exit(1);
}

const contentData = JSON.parse(fs.readFileSync(jsonPath, "utf8"));
const companyName = contentData.company_name;

// Create repo name from company name (slug)
const repoName = companyName
    .toLowerCase()
    .replace(/[^a-z0-9]/g, "");
// Absolute path to projects folder (hardcoded to your specific output directory)
const projectsBaseDir = "C:\\Users\\admin\\lp-output";

// Ensure the projects base directory exists
if (!fs.existsSync(projectsBaseDir)) {
    fs.mkdirSync(projectsBaseDir, { recursive: true });
}

// Absolute path to the landing-template folder
const templateDir = path.join(__dirname, "landing-template");

// Absolute path to where the new project folder will be created
const outputDir = path.join(projectsBaseDir, repoName);

// STEP 1 — Copy template into new project folder
console.log(`📁 Copying template to ${outputDir}...`);
fs.cpSync(templateDir, outputDir, { recursive: true });

// STEP 2 — Read the template HTML
let html = fs.readFileSync(path.join(outputDir, "index.html"), "utf8");

// STEP 3 — Replace placeholders
html = html.replace(/{{COMPANY_NAME}}/g, companyName);
html = html.replace(/{{HERO_TEXT}}/g, contentData.hero_tagline);
html = html.replace(/{{HERO_SUBTEXT}}/g, contentData.hero_subtext);

html = html.replace(/{{PRICE_STARTER}}/g, contentData.price_starter);
html = html.replace(/{{PRICE_PRO}}/g, contentData.price_pro);
html = html.replace(/{{PRICE_ENTERPRISE}}/g, contentData.price_enterprise);

// Features (Method)
if (contentData.features) {
    contentData.features.forEach((feature, i) => {
        html = html.replace(new RegExp(`{{FEATURE_${i + 1}_TITLE}}`, 'g'), feature.title);
        html = html.replace(new RegExp(`{{FEATURE_${i + 1}_DESC}}`, 'g'), feature.desc);
    });
}

// Use Cases
if (contentData.use_cases) {
    contentData.use_cases.forEach((caseData, i) => {
        html = html.replace(new RegExp(`{{USE_CASE_${i + 1}_TAG1}}`, 'g'), caseData.tag1);
        html = html.replace(new RegExp(`{{USE_CASE_${i + 1}_TAG2}}`, 'g'), caseData.tag2);
        html = html.replace(new RegExp(`{{USE_CASE_${i + 1}_TITLE}}`, 'g'), caseData.title);
        html = html.replace(new RegExp(`{{USE_CASE_${i + 1}_STAT}}`, 'g'), caseData.stat);
        html = html.replace(new RegExp(`{{USE_CASE_${i + 1}_DESC}}`, 'g'), caseData.desc);
    });
}

// FAQs
if (contentData.faqs) {
    contentData.faqs.forEach((faq, i) => {
        html = html.replace(new RegExp(`{{FAQ_${i + 1}_Q}}`, 'g'), faq.q);
        html = html.replace(new RegExp(`{{FAQ_${i + 1}_A}}`, 'g'), faq.a);
    });
}

// Testimonial
if (contentData.testimonial) {
    html = html.replace(/{{TESTIMONIAL_QUOTE}}/g, contentData.testimonial.quote);
    html = html.replace(/{{TESTIMONIAL_AUTHOR}}/g, contentData.testimonial.author);
    html = html.replace(/{{TESTIMONIAL_ROLE}}/g, contentData.testimonial.role);
}

// STEP 4 — Write modified HTML back
fs.writeFileSync(path.join(outputDir, "index.html"), html);
console.log("✅ Placeholders replaced successfully.");

// Move into the new project folder
process.chdir(outputDir);

// STEP 5 — Initialize git
console.log("📦 Initializing git repo...");
execSync("git init", { stdio: "inherit" });
execSync("git add .", { stdio: "inherit" });
execSync('git commit -m "initial commit"', { stdio: "inherit" });

// STEP 6 — Create private GitHub repo and push
console.log("🔗 Pushing to GitHub...");
// This creates the GitHub repo, sets up the origin remote, and pushes
execSync(`gh repo create ${repoName} --private --source=. --push`, {
    stdio: "inherit",
});

// STEP 7 — Link to Vercel and connect Git
console.log("🚀 Linking to Vercel...");
// Link the local folder to a Vercel project
execSync("vercel link --yes", { stdio: "inherit" });

console.log("🔗 Connecting GitHub to Vercel for auto-deployments...");
// Connect the Vercel project to the newly pushed GitHub repo
try {
    execSync("vercel git connect --yes", { stdio: "inherit" });
} catch (err) {
    // If it's already connected, we can ignore the error
    console.log("ℹ️ Repository already connected or connection step skipped.");
}

// STEP 8 — Trigger initial production deployment
console.log("🚀 Triggering initial production deployment...");
execSync("vercel --prod --yes", { stdio: "inherit" });

console.log("\n🎉 Setup complete. Vercel is now connected to your GitHub repo and will auto-deploy on every push.");