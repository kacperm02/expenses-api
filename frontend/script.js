const API_URL = "http://127.0.0.1:8000";

const expensesList = document.getElementById("expenses_list");
const expenseForm = document.getElementById("expense_form");
const totalAmount = document.getElementById("total_amount");
const totalExpenses = document.getElementById("total_expenses");
const averageAmount = document.getElementById("average_amount");
const categorySummary = document.getElementById("category_summary");
const formMessage = document.getElementById("form_message");
const listMessage = document.getElementById("list_message");

let editingExpenseId = null;

const formatPLN = amount => Number(amount).toLocaleString("pl-PL", {
    style: "currency",
    currency: "PLN"
});

const loadExpenses = async () => {
    const category = document.getElementById("filter_category").value;
    const sort = document.getElementById("sort_expenses").value;
    const params = new URLSearchParams();

    if (category) params.set("category", category);
    if (sort) params.set("sort", sort);

    try {
        const response = await fetch(`${API_URL}/expenses?${params.toString()}`);
        if (!response.ok) throw new Error("Nie udało się pobrać wydatków.");

        const data = await response.json();
        expensesList.innerHTML = "";

        if (data.length === 0) {
            listMessage.textContent = "Brak wydatków do wyświetlenia.";
            return;
        }

        listMessage.textContent = "";
        data.forEach(expense => {
            const row = document.createElement("tr");
            const date = new Date(expense.created_at).toLocaleDateString("pl-PL");

            row.innerHTML = `
                <td>${escapeHTML(expense.title)}</td>
                <td>${formatPLN(expense.amount)}</td>
                <td>${escapeHTML(expense.category)}</td>
                <td>${date}</td>
                <td>
                    <button class="small" data-action="update" data-id="${expense.id}">Edit</button>
                    <button class="small danger" data-action="delete" data-id="${expense.id}">Delete</button>
                </td>
            `;
            expensesList.appendChild(row);
        });
    } catch (error) {
        listMessage.textContent = error.message;
    }
};

const loadSummary = async () => {
    try {
        const response = await fetch(`${API_URL}/expenses/summary`);
        if (!response.ok) throw new Error("Nie udało się pobrać statystyk.");

        const data = await response.json();
        totalAmount.textContent = formatPLN(data.total_amount);
        totalExpenses.textContent = data.total_expenses;
        averageAmount.textContent = formatPLN(data.average_amount);
    } catch (error) {
        totalAmount.textContent = "—";
        totalExpenses.textContent = "—";
        averageAmount.textContent = "—";
        console.error(error);
    }

    await loadCategorySummary();
};

const loadCategorySummary = async () => {
    try {
        const response = await fetch(`${API_URL}/expenses/summary/categories`);
        if (!response.ok) throw new Error("Nie udało się pobrać kategorii.");

        const data = await response.json();
        categorySummary.innerHTML = "";

        if (data.length === 0) {
            categorySummary.textContent = "Brak danych do wyświetlenia.";
            return;
        }

        const maxAmount = Math.max(...data.map(item => item.total_amount), 1);

        data.forEach(item => {
            const row = document.createElement("div");
            row.className = "category-row";
            const width = (item.total_amount / maxAmount) * 100;
            row.innerHTML = `
                <strong>${escapeHTML(item.category)}</strong>
                <div class="bar-track"><div class="bar" style="width: ${width}%"></div></div>
                <span>${formatPLN(item.total_amount)}</span>
            `;
            categorySummary.appendChild(row);
        });
    } catch (error) {
        categorySummary.textContent = error.message;
    }
};

function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[char]);
}

expenseForm.addEventListener("submit", async event => {
    event.preventDefault();

    const expenseData = {
        title: document.getElementById("title").value.trim(),
        amount: Number(document.getElementById("amount").value),
        category: document.getElementById("categories").value
    };

    const isEditing = editingExpenseId !== null;
    const url = isEditing
        ? `${API_URL}/expenses/${editingExpenseId}`
        : `${API_URL}/expenses`;

    try {
        const response = await fetch(url, {
            method: isEditing ? "PUT" : "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(expenseData)
        });

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || "Nie udało się zapisać wydatku.");
        }

        expenseForm.reset();
        editingExpenseId = null;
        document.getElementById("submit_expense_button").textContent = "Save expense";
        document.getElementById("cancel_edit_button").hidden = true;
        formMessage.textContent = "Wydatek został zapisany.";

        await Promise.all([loadExpenses(), loadSummary()]);
    } catch (error) {
        formMessage.textContent = error.message;
    }
});

expensesList.addEventListener("click", async event => {
    const button = event.target.closest("button[data-action]");
    if (!button) return;

    const expenseId = button.dataset.id;
    const action = button.dataset.action;

    if (action === "delete") {
        if (!confirm("Czy na pewno chcesz usunąć ten wydatek?")) return;

        try {
            const response = await fetch(`${API_URL}/expenses/${expenseId}`, {
                method: "DELETE"
            });
            if (!response.ok) throw new Error("Nie udało się usunąć wydatku.");

            await Promise.all([loadExpenses(), loadSummary()]);
        } catch (error) {
            listMessage.textContent = error.message;
        }
    }

    if (action === "update") {
        try {
            const response = await fetch(`${API_URL}/expenses/${expenseId}`);
            if (!response.ok) throw new Error("Nie udało się pobrać wydatku.");

            const data = await response.json();
            editingExpenseId = expenseId;
            document.getElementById("title").value = data.title;
            document.getElementById("amount").value = data.amount;
            document.getElementById("categories").value = data.category;
            document.getElementById("submit_expense_button").textContent = "Update expense";
            document.getElementById("cancel_edit_button").hidden = false;
            formMessage.textContent = "Edytujesz wybrany wydatek.";
            document.getElementById("add_expense_section").scrollIntoView({behavior: "smooth"});
        } catch (error) {
            listMessage.textContent = error.message;
        }
    }
});

document.getElementById("cancel_edit_button").addEventListener("click", () => {
    expenseForm.reset();
    editingExpenseId = null;
    document.getElementById("submit_expense_button").textContent = "Save expense";
    document.getElementById("cancel_edit_button").hidden = true;
    formMessage.textContent = "";
});

document.getElementById("apply_filters_button").addEventListener("click", loadExpenses);

document.getElementById("clear_filters_button").addEventListener("click", () => {
    document.getElementById("filter_category").value = "";
    document.getElementById("sort_expenses").value = "";
    loadExpenses();
});

document.getElementById("export_csv_button").addEventListener("click", async () => {
    try {
        const response = await fetch(`${API_URL}/expenses`);
        if (!response.ok) throw new Error("Nie udało się wyeksportować danych.");

        const expenses = await response.json();
        const header = ["ID", "Title", "Amount", "Category", "Created at"];
        const rows = expenses.map(item => [
            item.id, item.title, item.amount, item.category, item.created_at
        ]);
        const csv = [header, ...rows]
            .map(row => row.map(value => `"${String(value ?? "").replace(/"/g, '""')}"`).join(";"))
            .join("\r\n");

        const blob = new Blob(["\uFEFF" + csv], {type: "text/csv;charset=utf-8;"});
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = "expenses.csv";
        link.click();
        URL.revokeObjectURL(url);
    } catch (error) {
        listMessage.textContent = error.message;
    }
});

loadExpenses();
loadSummary();
