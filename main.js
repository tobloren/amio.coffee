function readingTime(post) {
  const allText = [post.intro, ...post.content.map(c => c.text)].join(" ");
  const words = allText.trim().split(/\s+/).length;
  return Math.max(1, Math.round(words / 200));
}

function formatDate(dateStr) {
  if (!dateStr) return "";
  const d = new Date(dateStr);
  return d.toLocaleDateString("en-GB", { year: "numeric", month: "long" });
}

function tagsHTML(tags) {
  if (!tags || tags.length === 0) return "";
  return tags.slice(0, 3).map(t =>
    `<span class="blog-tag">${t}</span>`
  ).join("");
}

// Hochformat-Bilder erkennen: werden dann vollständig statt beschnitten gezeigt
function markPortrait(img) {
  if (img.naturalHeight > img.naturalWidth) {
    img.classList.add("portrait");
  }
}

fetch("posts.json")
  .then(res => {
    if (!res.ok) throw new Error("posts.json not found");
    return res.json();
  })
  .then(posts => { posts.sort((a, b) => new Date(b.date) - new Date(a.date));
    document.getElementById("blog-loading").style.display = "none";
    const container = document.getElementById("blog");

    posts.forEach(post => {
      const introParagraphs = post.intro
        .split("\n\n")
        .map(p => `<p>${p}</p>`)
        .join("");

      const contentHTML = post.content.map(item => {
        const paras = item.text.split("\n\n").map(p => `<p>${p}</p>`).join("");
        return `
          <div class="cafe-entry">
            <h3>${item.subtitle}</h3>
            <img src="${item.image}" alt="${item.imageAlt || item.subtitle}" class="image-blog" loading="lazy" onload="markPortrait(this)">
            <div class="blog-text">${paras}</div>
          </div>`;
      }).join("");

      const mins = readingTime(post);
      const dateFormatted = formatDate(post.date);
      const heroPos = post.imagePosition ? ` style="object-position: ${post.imagePosition};"` : "";

      container.innerHTML += `
        <article class="blog-container">
          <div class="blog-header">
            <img src="${post.image}" alt="${post.imageAlt || post.title}" class="image-blog"${heroPos} loading="lazy">
            <div class="blog-header-text">
              <h2>${post.title}</h2>
              <div class="blog-meta">
                ${dateFormatted ? `<span>📅 ${dateFormatted}</span>` : ""}
                <span>☕ ${mins} min read</span>
              </div>
              <div style="margin-bottom: 0.5rem;">
                ${tagsHTML(post.tags)}
              </div>
            </div>
          </div>
          <div class="blog-intro">
            <div class="blog-text">${introParagraphs}</div>
          </div>
          <div class="blog-actions">
            <button class="btn btn-primary" onclick="togglePost('${post.city}', this)" aria-expanded="false">
              Dive in ↓
            </button>
            <a class="btn btn-link read-link" href="blog/${post.slug}.html">Open as page →</a>
          </div>
          <div id="${post.city}" class="post-content" aria-hidden="true">
            ${contentHTML}
          </div>
        </article>`;
    });
  })
  .catch(err => {
    document.getElementById("blog-loading").innerHTML =
      "<p>Blog posts could not be loaded. Please try again later.</p>";
    console.error(err);
  });

function togglePost(id, btn) {
  const el = document.getElementById(id);
  const willOpen = el.style.display === "none" || el.style.display === "";
  el.style.display = willOpen ? "block" : "none";
  el.setAttribute("aria-hidden", willOpen ? "false" : "true");
  btn.setAttribute("aria-expanded", willOpen ? "true" : "false");
  btn.textContent = willOpen ? "Close ↑" : "Dive in ↓";
}

const btt = document.getElementById("back-to-top");
window.addEventListener("scroll", () => {
  btt.classList.toggle("visible", window.scrollY > 400);
}, { passive: true });
