// Feeds Tiny Pookie: reads Diya's contribution calendar and writes pookie.svg from the template.
// Run by .github/workflows/pookie.yml. Needs GITHUB_TOKEN (the workflow's own token is enough).
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const login = process.env.POOKIE_LOGIN || "diyaavirmani";
const out = process.env.POOKIE_OUT || join(here, "..", "..", "pookie.svg");
const token = process.env.GITHUB_TOKEN;
if (!token) throw new Error("GITHUB_TOKEN is not set");

const query = `query($login: String!) { user(login: $login) { createdAt
  contributionsCollection { contributionCalendar { weeks { contributionDays { date contributionCount } } } } } }`;
const res = await fetch("https://api.github.com/graphql", {
  method: "POST",
  headers: { Authorization: `bearer ${token}`, "Content-Type": "application/json", "User-Agent": "tiny-pookie" },
  body: JSON.stringify({ query, variables: { login } }),
});
const json = await res.json();
if (!res.ok || json.errors) throw new Error(`GitHub API: ${res.status} ${JSON.stringify(json.errors ?? json)}`);
const user = json.data.user;
const days = user.contributionsCollection.contributionCalendar.weeks.flatMap((w) => w.contributionDays);

const counts = days.map((d) => d.contributionCount);
const fed = counts.slice(-7).reduce((a, b) => a + b, 0);
// Today only breaks the streak once it is over, so start from yesterday when today is still empty.
let i = counts.length - 1;
if (counts[i] === 0) i--;
let streak = 0;
while (i >= 0 && counts[i] > 0) { streak++; i--; }
const awake = counts.slice(-2).some((c) => c > 0);
const age = Math.floor((Date.now() - Date.parse(user.createdAt)) / 86400000);
const love = Math.max(0, Math.min(10, Math.round(10 * (1 - Math.exp(-fed / 20)))));
const mood = !awake ? "sleepy" : streak >= 14 ? "thriving" : "happy";
const plural = (n, word) => `${n.toLocaleString("en-US")} ${word}${n === 1 ? "" : "s"}`;

const MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace";
const LX = 520, VX = 648, ROWS = [96, 124, 152, 180, 208];
const label = (y, text) => `<text x="${LX}" y="${y}" font-size="10.5" letter-spacing="1.8" fill="#ffc674">${text}</text>`;
const value = (y, text, cls = "") => `<text x="${VX}" y="${y}"${cls ? ` class="${cls}"` : ""} font-size="13.5" fill="#f3ebde">${text}</text>`;
const blocks = Array.from({ length: 10 }, (_, n) => n < love
  ? `<rect x="${VX + n * 15}" y="${ROWS[4] - 11}" width="11" height="11" fill="#ffc674"/>`
  : `<rect x="${VX + n * 15 + .75}" y="${ROWS[4] - 10.25}" width="9.5" height="9.5" fill="none" stroke="#3b4c86" stroke-width="1.5"/>`).join("");

const stats = `<g font-family="${MONO}">
${label(ROWS[0], "MOOD")}${value(ROWS[0], "sleepy", "mood-nap")}${awake ? value(ROWS[0], mood, "mood-up") : ""}
${label(ROWS[1], "FED THIS WEEK")}${value(ROWS[1], plural(fed, "contribution"))}
${label(ROWS[2], "STREAK")}${value(ROWS[2], plural(streak, "day"))}
${label(ROWS[3], "AGE")}${value(ROWS[3], plural(age, "day"))}
${label(ROWS[4], "LOVE")}${blocks}
<text x="${LX}" y="262" font-size="12" fill="#9fa9c9">it runs on my commits</text>
<text x="${LX}" y="281" font-size="12" fill="#9fa9c9">no commits, it naps</text>
</g>`;

const template = readFileSync(join(here, "template.svg"), "utf8");
writeFileSync(out, template.replace("{{MODE}}", awake ? "awake" : "sleepy").replace("<!--STATS-->", stats));
console.log(JSON.stringify({ login, awake, mood, fed, streak, age, love, out }));
