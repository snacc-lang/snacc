// `entries` stands in index.js: a name, the module or page it is on, what is said of it, and where that is.
const field = document.querySelector(".search input"), list = document.querySelector(".found");
const root = document.documentElement.dataset.root;
let at = 0;
// Best first: the whole name, its beginning, its last part, anywhere.
function rank(entry, words) {
    const name = entry.name.toLowerCase(), whole = `${entry.place}.${name}`.toLowerCase(), last = name.split(".").pop();
    if (!words.every(word => whole.includes(word))) return -1;
    const word = words[words.length - 1];
    return (name === word || last === word ? 0 : last.startsWith(word) || name.startsWith(word) ? 1 : name.includes(word) ? 2 : 3) * 100 + name.length;
}
function row({ name, place, about, page }, i) {
    const item = document.createElement("li"), link = document.createElement("a"), note = document.createElement("small");
    link.href = root + page;
    link.append(name || place);
    note.append(about ? `${place}  ${about}` : place);
    link.append(note);
    item.append(link);
    item.role = "option";
    item.ariaSelected = i === at;
    return item;
}
function show() {
    const words = field.value.toLowerCase().split(/\s+/).filter(Boolean);
    const all = words.length ? entries.map(entry => [rank(entry, words), entry]).filter(([score]) => score >= 0) : [];
    all.sort((a, b) => a[0] - b[0]);
    at = Math.max(0, Math.min(at, Math.min(all.length, 20) - 1));
    list.replaceChildren(...all.slice(0, 20).map(([, entry], i) => row(entry, i)));
}
field.addEventListener("input", () => { at = 0; show(); });
field.addEventListener("keydown", event => {
    if (event.key === "ArrowDown") at++;
    else if (event.key === "ArrowUp") at--;
    else if (event.key === "Enter") return list.children[at]?.firstChild.click();
    else if (event.key === "Escape") { field.value = ""; field.blur(); }
    else return;
    event.preventDefault();
    show();
});
list.addEventListener("click", () => { field.value = ""; show(); });
document.addEventListener("keydown", event => {
    if (event.key === "/" && document.activeElement !== field) { event.preventDefault(); field.focus(); }
});
