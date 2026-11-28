const bookId = document.body.dataset.book;
const chapters = [...document.querySelectorAll(".chapter")];
const progressLabel = document.querySelector("[data-progress]");

const storageKey = (name) => `booklab:${bookId}:${name}`;
const load = (name, fallback) => JSON.parse(localStorage.getItem(storageKey(name))) ?? fallback;
const store = (name, value) => localStorage.setItem(storageKey(name), JSON.stringify(value));
const currentChapter = () => chapters.find((chapter) => !chapter.hidden);

function showChapter() {
  const anchor = location.hash.slice(1) || load("last", chapters[0].id);
  const chapterId = anchor.split("-")[0];
  if (!document.getElementById(chapterId)) return;
  for (const chapter of chapters) chapter.hidden = chapter.id !== chapterId;
  for (const item of document.querySelectorAll("[data-toc]")) {
    item.toggleAttribute("data-current", item.dataset.toc === chapterId);
  }
  const section = anchor === chapterId ? null : document.getElementById(anchor);
  section ? section.scrollIntoView() : window.scrollTo(0, 0);
  store("last", anchor);
}

function trackReading() {
  const scrollable = document.documentElement.scrollHeight - window.innerHeight;
  const ratio = scrollable > 0 ? Math.min(1, window.scrollY / scrollable) : 1;
  const ratios = load("ratios", {});
  const id = currentChapter().id;
  ratios[id] = Math.max(ratios[id] ?? 0, ratio);
  const total = chapters.reduce((sum, chapter) => sum + (ratios[chapter.id] ?? 0), 0);
  const percent = Math.round((100 * total) / chapters.length);
  store("ratios", ratios);
  store("progress", percent);
  progressLabel.textContent = `${percent}%`;
}

function renderBookmarks() {
  const items = load("bookmarks", []).map(({ anchor, title }) => {
    const link = Object.assign(document.createElement("a"), {
      href: `#${anchor}`,
      textContent: title,
    });
    const item = document.createElement("li");
    item.append(link);
    return item;
  });
  document.querySelector("[data-bookmarks]").replaceChildren(...items);
}

function addBookmark() {
  const sections = [...currentChapter().querySelectorAll("section")];
  const section = sections.findLast((s) => s.getBoundingClientRect().top < 120) ?? sections[0];
  const heading = section.querySelector("h2") ?? currentChapter().querySelector("h1");
  const others = load("bookmarks", []).filter((bookmark) => bookmark.anchor !== section.id);
  store("bookmarks", [...others, { anchor: section.id, title: heading.textContent }]);
  renderBookmarks();
}

function toggleTheme() {
  const theme = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  document.documentElement.dataset.theme = theme;
  localStorage.setItem("booklab:theme", theme);
}

document.querySelector("[data-theme-toggle]").addEventListener("click", toggleTheme);
if (chapters.length) {
  if (matchMedia("(max-width: 60rem)").matches) document.querySelector(".contents").open = false;
  window.addEventListener("hashchange", showChapter);
  window.addEventListener("scroll", () => requestAnimationFrame(trackReading), { passive: true });
  document.querySelector("[data-bookmark]").addEventListener("click", addBookmark);
  showChapter();
  renderBookmarks();
  progressLabel.textContent = `${load("progress", 0)}%`;
}
