async function login() {
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    if (!email || !password) {
        alert("Inserisci email e password");
        return;
    }

    const res = await fetch("/auth/login", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({email, password})
    });

    const data = await res.json();
    alert(data.message || data.error);

    if (res.status === 200) {
        location.href = "/static/tasks.html";
    }
}

async function registerUser() {
    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;

    if (!email || !password) {
        alert("Inserisci email e password");
        return;
    }

    const res = await fetch("/auth/register", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({email, password})
    });

    const data = await res.json();
    alert(data.message || data.error);

    if (res.status === 201) {
        location.href = "/static/login.html";
    }
}

async function logout() {
    await fetch("/auth/logout", {method: "POST"});
    location.href = "/static/login.html";
}

async function loadTasks() {
    const res = await fetch("/tasks");

    if (res.status !== 200) {
        location.href = "/static/login.html";
        return;
    }

    const data = await res.json();
    const list = document.getElementById("taskList");
    list.innerHTML = "";

    (data.items || []).forEach(t => {
        const li = document.createElement("li");
        li.className = t.done ? "done" : "";

        const textSpan = document.createElement("span");
        textSpan.textContent = t.text;

        const actions = document.createElement("div");

        const toggle = document.createElement("button");
        toggle.className = "icon-btn";
        toggle.innerHTML = t.done
            ? '<i class="fa-solid fa-rotate-left"></i>'
            : '<i class="fa-solid fa-check"></i>';
        toggle.onclick = () => updateTask(t.id, !t.done);

        const del = document.createElement("button");
        del.className = "icon-btn";
        del.innerHTML = '<i class="fa-solid fa-trash"></i>';
        del.onclick = () => deleteTask(t.id);

        actions.appendChild(toggle);
        actions.appendChild(del);

        li.appendChild(textSpan);
        li.appendChild(actions);
        list.appendChild(li);
    });
}

async function addTask() {
    const input = document.getElementById("taskText");
    const text = input.value.trim();

    if (!text) {
        alert("Inserisci un testo");
        return;
    }

    const res = await fetch("/tasks", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({text})
    });

    if (res.status !== 201) {
        const data = await res.json();
        alert(data.error || "Errore");
        return;
    }

    input.value = "";
    loadTasks();
}

async function updateTask(id, done) {
    const res = await fetch(`/tasks/${id}`, {
        method: "PUT",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({bCompleted: done})
    });

    if (res.status !== 200) {
        alert("Errore nell'aggiornamento");
        return;
    }

    loadTasks();
}

async function deleteTask(id) {
    const res = await fetch(`/tasks/${id}`, {
        method: "DELETE"
    });

    if (res.status !== 200) {
        alert("Errore nell'eliminazione");
        return;
    }

    loadTasks();
}

if (location.pathname.endsWith("tasks.html")) {
    loadTasks();
}
