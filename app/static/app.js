const $ = (selector) => document.querySelector(selector);

const tabs = document.querySelectorAll(".tab");
const panels = {
  zotero: $("#zotero-panel"),
  converter: $("#converter-panel"),
};

let librariesCache = [];
let selectedLibrary = null;
let selectedAttachments = new Set();
let itemsCache = [];
let collapsedCollections = new Set();

tabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    tabs.forEach((item) => item.classList.remove("is-active"));
    Object.values(panels).forEach((panel) => panel.classList.remove("is-active"));
    tab.classList.add("is-active");
    panels[tab.dataset.tab].classList.add("is-active");
  });
});

const writeOutput = (selector, data) => {
  const el = $(selector);
  el.textContent = typeof data === "string" ? data : JSON.stringify(data, null, 2);
};

const buildLibraryTree = (libraries) => {
  const byId = new Map();
  const roots = [];

  libraries.forEach((library) => {
    byId.set(library.collectionID, { ...library, children: [] });
  });

  byId.forEach((library) => {
    if (library.parentCollectionID && byId.has(library.parentCollectionID)) {
      byId.get(library.parentCollectionID).children.push(library);
    } else {
      roots.push(library);
    }
  });

  const sortNodes = (nodes) => {
    nodes.sort((a, b) => a.name.localeCompare(b.name));
    nodes.forEach((node) => sortNodes(node.children));
  };

  sortNodes(roots);
  return roots;
};

const getSelectedAttachmentStats = () => {
  const selected = selectedAttachments.size;
  const total = itemsCache.reduce((count, item) => count + item.attachments.length, 0);
  return { selected, total };
};

const updateAttachmentStats = () => {
  const { selected, total } = getSelectedAttachmentStats();
  const selectedCountEl = document.querySelector("#selected-attachments-count");
  if (selectedCountEl) {
    selectedCountEl.textContent = `${selected} de ${total}`;
  }
};

const renderLibraryNode = (library, container, depth = 0) => {
  const hasChildren = library.children.length > 0;
  const isCollapsed = collapsedCollections.has(library.collectionID);
  const item = document.createElement("button");
  item.type = "button";
  item.className = `library-item ${selectedLibrary?.collectionID === library.collectionID ? "is-selected" : ""}`;
  item.style.marginLeft = `${depth * 14}px`;
  item.innerHTML = `
    <span>
      <strong>${library.name}</strong>
      <div class="attachment-meta">ID ${library.collectionID}</div>
      <div class="attachment-meta">Items: ${library.itemCount} · Con archivos: ${library.itemWithAttachmentsCount} · Archivos: ${library.attachmentCount}</div>
      ${library.parentCollectionName ? `<div class="attachment-meta">Padre: ${library.parentCollectionName}</div>` : ""}
    </span>
    <span>${hasChildren ? (isCollapsed ? "+" : "-") : "Seleccionar"}</span>
  `;

  item.addEventListener("click", () => {
    if (hasChildren) {
      if (collapsedCollections.has(library.collectionID)) {
        collapsedCollections.delete(library.collectionID);
      } else {
        collapsedCollections.add(library.collectionID);
      }
      renderLibraries();
      return;
    }

    selectedLibrary = library;
    renderLibraries();
    loadCollectionItems(library.collectionID);
  });

  container.appendChild(item);

  if (!isCollapsed) {
    library.children.forEach((child) => renderLibraryNode(child, container, depth + 1));
  }
};

const renderAttachments = () => {
  const list = $("#attachments-list");
  list.innerHTML = "";

  if (!selectedLibrary) {
    list.innerHTML = '<p class="attachment-meta">Selecciona una biblioteca para ver sus archivos.</p>';
    updateAttachmentStats();
    return;
  }

  $("#selected-library").textContent = selectedLibrary.name;

  if (!itemsCache.length) {
    list.innerHTML = '<p class="attachment-meta">Esta biblioteca no tiene items listados.</p>';
    updateAttachmentStats();
    return;
  }

  itemsCache.forEach((itemData) => {
    const wrapper = document.createElement("div");
    wrapper.className = "attachment-item";

    const header = document.createElement("div");
    header.innerHTML = `<strong>${itemData.title}</strong><div class="attachment-meta">Item ${itemData.itemID}</div>`;
    wrapper.appendChild(header);

    const attachments = document.createElement("div");
    attachments.className = "attachments";

    itemData.attachments.forEach((attachment) => {
      const sourcePath = attachment.fullPath ?? attachment.path;
      const row = document.createElement("label");
      row.className = "attachment-item";
      row.innerHTML = `
        <input type="checkbox" data-source="${sourcePath}" ${selectedAttachments.has(sourcePath) ? "checked" : ""}>
        <span>
          <strong>${attachment.filename}</strong>
          <div class="attachment-meta">${attachment.relativePath}</div>
        </span>
      `;

      row.querySelector("input").addEventListener("change", (event) => {
        if (event.target.checked) {
          selectedAttachments.add(sourcePath);
        } else {
          selectedAttachments.delete(sourcePath);
        }
        updateAttachmentStats();
      });

      attachments.appendChild(row);
    });

    wrapper.appendChild(attachments);
    list.appendChild(wrapper);
  });

  updateAttachmentStats();
};

const renderLibraries = () => {
  const list = $("#libraries-list");
  list.innerHTML = "";

  if (!librariesCache.length) {
    list.innerHTML = '<p class="attachment-meta">No hay bibliotecas cargadas todavía.</p>';
    return;
  }

  const tree = buildLibraryTree(librariesCache);
  tree.forEach((library) => renderLibraryNode(library, list));
};

$("#load-libraries").addEventListener("click", async () => {
  const databasePath = $("#zotero-db").value.trim();
  const url = new URL("/api/zotero/libraries", window.location.origin);
  if (databasePath) url.searchParams.set("database_path", databasePath);

  const response = await fetch(url);
  const data = await response.json();
  librariesCache = data.data ?? [];
  selectedLibrary = librariesCache[0] ?? null;
  renderLibraries();
  if (selectedLibrary) {
    await loadCollectionItems(selectedLibrary.collectionID);
  } else {
    itemsCache = [];
    selectedAttachments = new Set();
    renderAttachments();
  }
});

const loadCollectionItems = async (collectionId) => {
  const databasePath = $("#zotero-db").value.trim();
  const storageDir = $("#storage-dir").value.trim();
  const url = new URL(`/api/zotero/libraries/${collectionId}/items`, window.location.origin);
  if (databasePath) url.searchParams.set("database_path", databasePath);
  if (storageDir) url.searchParams.set("storage_dir", storageDir);

  const response = await fetch(url);
  const data = await response.json();
  itemsCache = data.data ?? [];
  selectedAttachments = new Set(
    itemsCache.flatMap((item) => item.attachments.map((attachment) => attachment.fullPath ?? attachment.path))
  );
  renderAttachments();
};

$("#copy-files").addEventListener("click", async () => {
  const destinationDir = $("#copy-destination").value.trim();
  const sourcePaths = Array.from(selectedAttachments);

  const response = await fetch("/api/zotero/copy", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ source_paths: sourcePaths, destination_dir: destinationDir }),
  });

  writeOutput("#copy-output", await response.json());
});

$("#count-pdfs").addEventListener("click", async () => {
  const source = $("#source-dir").value.trim();
  const response = await fetch("/api/converter/count", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ source }),
  });

  const data = await response.json();
  $("#pdf-count").textContent = data.count ?? 0;
});

$("#process-pdfs").addEventListener("click", () => {
  const source = $("#source-dir").value.trim();
  const destination = $("#destination-dir").value.trim();
  const url = new URL("/api/converter/process", window.location.origin);
  url.searchParams.set("source", source);
  url.searchParams.set("destination", destination);

  const consoleEl = $("#console");
  consoleEl.textContent = "";

  const sourceStream = new EventSource(url);

  sourceStream.onmessage = (event) => {
    const data = JSON.parse(event.data);
    const line = `[${data.status}] ${data.file ?? data.message ?? ""}`.trim();
    consoleEl.textContent += `${line}\n`;

    if (typeof data.progress === "number") {
      $("#progress-bar").style.width = `${data.progress}%`;
      $("#progress-value").textContent = `${data.progress}%`;
    }

    if (data.status === "done") {
      sourceStream.close();
    }
  };

  sourceStream.onerror = () => {
    consoleEl.textContent += "[error] Se perdió la conexión SSE\n";
    sourceStream.close();
  };
});
