<a href="https://cawotlynn.github.io/portfolio/"><img src="assets/header.svg" width="824" alt="Hello, I'm Song Tung Lynn"></a>

### First-year Computer Science (AI) student building web apps that make teaching and studying easier.

I study at the University of Malaya and volunteer each week as a tutor with Ajar-Ajar Malaysia, which is where the idea for Worksheet Studio came from. I mostly work in TypeScript and React. **I'm looking for my first software engineering or AI internship.**

<p>
  <a href="https://cawotlynn.github.io/portfolio/"><img src="assets/button-portfolio.svg" height="40" alt="View portfolio"></a>
  <a href="https://cawotlynn.github.io/portfolio/Song_Tung_Lynn_CV.pdf"><img src="assets/button-cv.svg" height="40" alt="Read my CV"></a>
  <a href="https://www.linkedin.com/in/song-tung-lynn-917035310/"><img src="assets/button-linkedin.svg" height="40" alt="LinkedIn"></a>
  <a href="mailto:tunglynn20@gmail.com"><img src="assets/button-email.svg" height="40" alt="Email me"></a>
</p>

## Featured projects

<p>
  <a href="https://worksheet-studio-six.vercel.app/"><picture><source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/cawotlynn/cawotlynn/main/assets/card-worksheet-studio-mobile.svg"><img src="assets/card-worksheet-studio.svg" width="824" alt="Worksheet Studio: builds printable worksheets with answer keys from the Malaysian syllabus, in English, Chinese or both. React, TypeScript, Supabase. Open live demo."></picture></a>
</p>
<p>
  <a href="https://particles-field.netlify.app/"><picture><source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/cawotlynn/cawotlynn/main/assets/card-particle-field-mobile.svg"><img src="assets/card-particle-field.svg" width="410" alt="Particle Field: a sphere of 3,000 particles that you move, resize and burst with hand gestures over your webcam. JavaScript, Three.js, MediaPipe. Open live demo."></picture></a>
  <a href="https://flashcard-app-ten-psi.vercel.app/"><picture><source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/cawotlynn/cawotlynn/main/assets/card-flashcards-mobile.svg"><img src="assets/card-flashcards.svg" width="410" alt="Flashcards: turns notes, slides and screenshots into flashcards, then uses your ratings to schedule each review. TypeScript, Vite, Playwright. Open live demo."></picture></a>
</p>

**Source code:** [Worksheet Studio](https://github.com/cawotlynn/worksheet-studio), [Particle Field](https://github.com/cawotlynn/Particle-field), [Flashcards](https://github.com/cawotlynn/flashcard-app)

<details>
<summary><b>How Worksheet Studio works</b></summary>
<br>

- One Zod schema produces the TypeScript types, the JSON Schema sent to Gemini, and the check on its reply. A bad reply is retried once, then reported as an error.
- Saved worksheets are private. Supabase anonymous sign-in and row level security limit every query to its owner, with no account needed.
- 33 automated tests in Vitest cover worksheet generation, the library and the syllabus logic.
- The public demo uses samples I prepared in advance, so it needs no API key and exposes none.

</details>

<details>
<summary><b>How Particle Field works</b></summary>
<br>

- MediaPipe Hands tracks up to two hands in the browser. No video is sent to a server.
- One hand moves and spins the sphere, two hands resize it, and a pinch charges the burst.
- Mouse and touch controls mean it also works without a camera.

</details>

<details>
<summary><b>How Flashcards works</b></summary>
<br>

- Imports CSV, TXT, PDF, PowerPoint and image files with PDF.js and Tesseract.js. Files are read on your device and never uploaded.
- Again, Hard, Good and Easy ratings decide when each card is next due.
- The dashboard's mastery ring, 7-day chart and 12-week heatmap are built with CSS and inline SVG, without a chart library.
- Playwright tests cover studying, the dashboard and file imports.

</details>

## Tech stack

<table>
  <tr><td><b>Languages</b></td><td>TypeScript, JavaScript, HTML/CSS, plus Java and Python from coursework</td></tr>
  <tr><td><b>Frameworks and tools</b></td><td>React, Tailwind CSS, Three.js, Supabase, Git</td></tr>
  <tr><td><b>Concepts</b></td><td>Object-oriented programming, automated testing, checking AI output against a schema</td></tr>
</table>
