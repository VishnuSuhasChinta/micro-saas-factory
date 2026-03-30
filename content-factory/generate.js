const fs = require('fs');
const path = require('path');
const puppeteer = require('puppeteer');

const DEFAULT_TEMPLATE = 'minimal-light';
const TEMPLATES_DIR = 'templates';
const OUTPUT_DIR = 'output';

function parseArgs() {
  const args = process.argv.slice(2);
  if (args.length < 1) {
    console.log('Usage: node generate.js <input_file.json> [-t template_name]');
    console.log(`Default template: ${DEFAULT_TEMPLATE}`);
    process.exit(1);
  }
  
  const inputFile = args[0];
  let template = DEFAULT_TEMPLATE;
  
  const tIndex = args.indexOf('-t');
  if (tIndex !== -1 && args[tIndex + 1]) {
    template = args[tIndex + 1];
  }
  
  return { inputFile, template };
}

function loadTemplate(templateName) {
  const templatePath = path.join(TEMPLATES_DIR, `${templateName}.html`);
  if (!fs.existsSync(templatePath)) {
    console.error(`Error: Template "${templateName}" not found in ${TEMPLATES_DIR}/`);
    process.exit(1);
  }
  return fs.readFileSync(templatePath, 'utf8');
}

function loadData(inputFile) {
  if (!fs.existsSync(inputFile)) {
    console.error(`Error: ${inputFile} not found`);
    process.exit(1);
  }
  const data = JSON.parse(fs.readFileSync(inputFile, 'utf8'));
  if (!data.content_title || !Array.isArray(data.slides)) {
    console.error('Error: JSON must have "content_title" and "slides" array');
    process.exit(1);
  }
  return { contentTitle: data.content_title, slides: data.slides };
}

function renderSlide(html, slide) {
  return html
    .replace('{{slide_number}}', slide.slide || '')
    .replace('{{heading}}', slide.heading || '')
    .replace('{{subheading}}', slide.subheading || '')
    .replace('{{paragraph}}', slide.paragraph || '');
}

async function generatePng(slides, template) {
  const templateHtml = loadTemplate(template);
  
  const browser = await puppeteer.launch({
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox']
  });
  
  const page = await browser.newPage();
  await page.setViewport({ width: 1080, height: 1080 });
  
  const results = [];
  
  for (const slide of slides) {
    const html = renderSlide(templateHtml, slide);
    await page.setContent(html, { waitUntil: 'networkidle0' });
    
    const buffer = await page.screenshot({
      type: 'png',
      clip: { x: 0, y: 0, width: 1080, height: 1080 }
    });
    
    results.push({ slide, buffer });
  }
  
  await browser.close();
  return results;
}

async function main() {
  const { inputFile, template } = parseArgs();
  const { contentTitle, slides } = loadData(inputFile);
  
  const now = new Date();
  const dateStr = now.toISOString().slice(0, 10).replace(/-/g, '');
  const timeStr = now.toTimeString().slice(0, 8).replace(/:/g, '');
  
  const outputSubdir = path.join(OUTPUT_DIR, `${contentTitle}_${dateStr}_${timeStr}`);
  fs.mkdirSync(outputSubdir, { recursive: true });
  
  console.log(`Template: ${template}`);
  console.log(`Found ${slides.length} slides`);
  console.log(`Output: ${outputSubdir}`);
  
  const results = await generatePng(slides, template);
  
  for (const { slide, buffer } of results) {
    const filename = `slide-${String(slide.slide).padStart(2, '0')}.png`;
    const outputPath = path.join(outputSubdir, filename);
    fs.writeFileSync(outputPath, buffer);
    console.log(`Created: ${filename}`);
  }
  
  console.log('Done!');
}

main().catch(console.error);
