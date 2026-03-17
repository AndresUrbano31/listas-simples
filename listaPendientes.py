"""
Pending Task Manager — Singly Linked List Implementation
=========================================================
A desktop application that manages a list of pending tasks using a
singly linked list as the core data structure.

Each Node stores one task and a reference (pointer) to the next node
in the chain, exactly as the theoretical model describes.

Architecture:
    Node              → atomic unit: task data + next pointer
    TaskLinkedList    → data structure: head pointer + all list operations
    TaskManagerApp    → GUI layer: Tkinter interface wired to the linked list

Author  : Workshop — Data Structures
Topic   : Simple (Singly) Linked Lists applied to a real case study
GUI     : Tkinter (standard library — no external dependencies)
Language: Python 3.8+
"""

import tkinter as tk
from tkinter import messagebox, font as tkfont
from datetime import datetime


# ─────────────────────────────────────────────
#  DATA LAYER — Singly Linked List
# ─────────────────────────────────────────────

class Node:
    """
    Atomic unit of the singly linked list.

    Attributes
    ----------
    task : str
        The text description of the pending task.
    created_at : str
        Timestamp recorded when the node is created.
    completed : bool
        Whether the task has been marked as done.
    next : Node | None
        Pointer to the next node in the chain.
        None indicates the end of the list (tail).
    """

    def __init__(self, task: str) -> None:
        self.task: str = task
        self.created_at: str = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.completed: bool = False
        self.next: "Node | None" = None

    def __repr__(self) -> str:
        status = "✓" if self.completed else "○"
        return f"Node({status} | {self.task!r})"


class TaskLinkedList:
    """
    Singly linked list that stores and manages pending tasks.

    The list maintains a single pointer (head) to the first node.
    Every operation traverses the chain by following .next references.

    Attributes
    ----------
    head : Node | None
        Entry point of the list. None means the list is empty.
    _size : int
        Cached count of nodes (avoids full traversal for len()).
    """

    def __init__(self) -> None:
        self.head: Node | None = None
        self._size: int = 0

    # ── Core operations ────────────────────────────────────────────

    def append(self, task: str) -> Node:
        """
        Insert a new task node at the END of the list.

        Traverses to the last node and sets its .next pointer
        to the newly created node.

        Parameters
        ----------
        task : str
            Description of the task to add.

        Returns
        -------
        Node
            The newly created and appended node.
        """
        new_node = Node(task)

        if self.head is None:
            # Empty list: the new node becomes the head
            self.head = new_node
        else:
            # Traverse to the last node
            current = self.head
            while current.next is not None:
                current = current.next
            # Link the tail to the new node
            current.next = new_node

        self._size += 1
        return new_node

    def prepend(self, task: str) -> Node:
        """
        Insert a new task node at the BEGINNING of the list.

        The new node's .next pointer is set to the current head,
        then the head pointer is updated to the new node.

        Parameters
        ----------
        task : str
            Description of the task to add.

        Returns
        -------
        Node
            The newly created node (now the head).
        """
        new_node = Node(task)
        new_node.next = self.head
        self.head = new_node
        self._size += 1
        return new_node

    def delete(self, task: str) -> bool:
        """
        Remove the FIRST node whose task text matches the given string.

        Maintains pointer integrity by re-linking the predecessor node's
        .next to skip over the deleted node.

        Parameters
        ----------
        task : str
            Exact task text of the node to delete.

        Returns
        -------
        bool
            True if a node was found and deleted; False otherwise.
        """
        if self.head is None:
            return False

        # Special case: the head node is the target
        if self.head.task == task:
            self.head = self.head.next
            self._size -= 1
            return True

        # General case: traverse until we find the predecessor
        current = self.head
        while current.next is not None:
            if current.next.task == task:
                current.next = current.next.next   # skip the target node
                self._size -= 1
                return True
            current = current.next

        return False  # node not found

    def toggle_complete(self, task: str) -> bool:
        """
        Flip the completed flag of the node matching the given task text.

        Parameters
        ----------
        task : str
            Exact task text to search for.

        Returns
        -------
        bool
            True if found and toggled; False if not found.
        """
        current = self.head
        while current is not None:
            if current.task == task:
                current.completed = not current.completed
                return True
            current = current.next
        return False

    def search(self, keyword: str) -> list[Node]:
        """
        Return all nodes whose task text contains the keyword (case-insensitive).

        Parameters
        ----------
        keyword : str
            Substring to search for within task descriptions.

        Returns
        -------
        list[Node]
            Ordered list of matching nodes (may be empty).
        """
        results: list[Node] = []
        keyword_lower = keyword.lower()
        current = self.head
        while current is not None:
            if keyword_lower in current.task.lower():
                results.append(current)
            current = current.next
        return results

    def to_list(self) -> list[Node]:
        """
        Return all nodes as a Python list, preserving insertion order.

        Returns
        -------
        list[Node]
            All nodes from head to tail.
        """
        nodes: list[Node] = []
        current = self.head
        while current is not None:
            nodes.append(current)
            current = current.next
        return nodes

    def clear(self) -> None:
        """Remove all nodes by resetting the head pointer to None."""
        self.head = None
        self._size = 0

    # ── Properties ─────────────────────────────────────────────────

    @property
    def size(self) -> int:
        """Number of nodes currently in the list."""
        return self._size

    @property
    def is_empty(self) -> bool:
        """True if the list contains no nodes."""
        return self.head is None

    @property
    def pending_count(self) -> int:
        """Number of nodes where completed is False."""
        count = 0
        current = self.head
        while current is not None:
            if not current.completed:
                count += 1
            current = current.next
        return count

    def __len__(self) -> int:
        return self._size

    def __repr__(self) -> str:
        nodes = self.to_list()
        chain = " → ".join(str(n) for n in nodes)
        return f"TaskLinkedList([{chain}])"


# ─────────────────────────────────────────────
#  PRESENTATION LAYER — Tkinter GUI
# ─────────────────────────────────────────────

# ── Color palette ──────────────────────────────
PALETTE = {
    "bg_dark":      "#1A1A2E",
    "bg_card":      "#16213E",
    "bg_input":     "#0F3460",
    "accent":       "#E94560",
    "accent_light": "#FF6B81",
    "success":      "#4ECCA3",
    "text_primary": "#EAEAEA",
    "text_muted":   "#7F8C8D",
    "border":       "#2C2C54",
    "done_text":    "#4A4A6A",
    "node_arrow":   "#E94560",
}


class TaskManagerApp(tk.Tk):
    """
    Main application window.

    Inherits from tk.Tk so the instance IS the root window.
    Manages the TaskLinkedList and all Tkinter widgets.

    Responsibilities
    ----------------
    - Build and layout all GUI widgets.
    - Route user actions (button clicks, key presses) to the data layer.
    - Refresh the display whenever the linked list changes.
    """

    # ── Initialization ─────────────────────────────────────────────

    def __init__(self) -> None:
        super().__init__()
        self._task_list = TaskLinkedList()
        self._search_var = tk.StringVar()
        self._search_var.trace_add("write", self._on_search_change)
        self._setup_window()
        self._build_fonts()
        self._build_ui()
        self._seed_demo_tasks()

    def _setup_window(self) -> None:
        """Configure the root window geometry and styling."""
        self.title("Pending Task Manager — Singly Linked List")
        self.geometry("780x640")
        self.minsize(680, 520)
        self.configure(bg=PALETTE["bg_dark"])
        self.resizable(True, True)

    def _build_fonts(self) -> None:
        """Pre-build font objects used across the UI."""
        self.font_title  = tkfont.Font(family="Segoe UI", size=16, weight="bold")
        self.font_header = tkfont.Font(family="Segoe UI", size=11, weight="bold")
        self.font_body   = tkfont.Font(family="Segoe UI", size=10)
        self.font_mono   = tkfont.Font(family="Courier New", size=9)
        self.font_badge  = tkfont.Font(family="Segoe UI", size=9, weight="bold")
        self.font_done   = tkfont.Font(family="Segoe UI", size=10, overstrike=True)

    # ── UI construction ────────────────────────────────────────────

    def _build_ui(self) -> None:
        """Assemble the full interface layout."""
        self._build_header()
        self._build_input_panel()
        self._build_search_bar()
        self._build_list_frame()
        self._build_status_bar()

    def _build_header(self) -> None:
        """Top banner with title and linked-list concept label."""
        header = tk.Frame(self, bg=PALETTE["bg_card"], pady=14)
        header.pack(fill=tk.X)

        tk.Label(
            header,
            text="◈  Pending Task Manager",
            font=self.font_title,
            bg=PALETTE["bg_card"],
            fg=PALETTE["accent"],
        ).pack(side=tk.LEFT, padx=20)

        tk.Label(
            header,
            text="Singly Linked List  [ head → node → node → None ]",
            font=self.font_mono,
            bg=PALETTE["bg_card"],
            fg=PALETTE["text_muted"],
        ).pack(side=tk.RIGHT, padx=20)

    def _build_input_panel(self) -> None:
        """Input row: text entry + Add / Prepend buttons."""
        panel = tk.Frame(self, bg=PALETTE["bg_dark"], pady=10, padx=16)
        panel.pack(fill=tk.X)

        tk.Label(
            panel,
            text="New task:",
            font=self.font_header,
            bg=PALETTE["bg_dark"],
            fg=PALETTE["text_primary"],
        ).pack(side=tk.LEFT, padx=(0, 8))

        self._entry = tk.Entry(
            panel,
            font=self.font_body,
            bg=PALETTE["bg_input"],
            fg=PALETTE["text_primary"],
            insertbackground=PALETTE["accent"],
            relief=tk.FLAT,
            bd=6,
        )
        self._entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self._entry.bind("<Return>", lambda _: self._on_add_task())

        btn_add = tk.Button(
            panel,
            text="＋ Add to end",
            font=self.font_badge,
            bg=PALETTE["accent"],
            fg="white",
            activebackground=PALETTE["accent_light"],
            activeforeground="white",
            relief=tk.FLAT,
            padx=12,
            pady=5,
            cursor="hand2",
            command=self._on_add_task,
        )
        btn_add.pack(side=tk.LEFT, padx=(0, 6))

        btn_pre = tk.Button(
            panel,
            text="⇤ Prepend",
            font=self.font_badge,
            bg=PALETTE["bg_input"],
            fg=PALETTE["accent_light"],
            activebackground=PALETTE["border"],
            activeforeground=PALETTE["accent_light"],
            relief=tk.FLAT,
            padx=12,
            pady=5,
            cursor="hand2",
            command=self._on_prepend_task,
        )
        btn_pre.pack(side=tk.LEFT)

    def _build_search_bar(self) -> None:
        """Search / filter row below the input panel."""
        bar = tk.Frame(self, bg=PALETTE["bg_dark"], padx=16, pady=4)
        bar.pack(fill=tk.X)

        tk.Label(
            bar,
            text="🔍 Filter:",
            font=self.font_body,
            bg=PALETTE["bg_dark"],
            fg=PALETTE["text_muted"],
        ).pack(side=tk.LEFT, padx=(0, 6))

        tk.Entry(
            bar,
            textvariable=self._search_var,
            font=self.font_body,
            bg=PALETTE["bg_input"],
            fg=PALETTE["text_primary"],
            insertbackground=PALETTE["accent"],
            relief=tk.FLAT,
            bd=5,
            width=30,
        ).pack(side=tk.LEFT)

        btn_clear_search = tk.Button(
            bar,
            text="✕ Clear filter",
            font=self.font_badge,
            bg=PALETTE["bg_dark"],
            fg=PALETTE["text_muted"],
            relief=tk.FLAT,
            cursor="hand2",
            command=lambda: self._search_var.set(""),
        )
        btn_clear_search.pack(side=tk.LEFT, padx=8)

        btn_clear_all = tk.Button(
            bar,
            text="🗑 Clear all",
            font=self.font_badge,
            bg=PALETTE["bg_dark"],
            fg=PALETTE["accent"],
            relief=tk.FLAT,
            cursor="hand2",
            command=self._on_clear_all,
        )
        btn_clear_all.pack(side=tk.RIGHT)

    def _build_list_frame(self) -> None:
        """Scrollable canvas area that renders the linked-list nodes."""
        container = tk.Frame(self, bg=PALETTE["bg_dark"], padx=16, pady=8)
        container.pack(fill=tk.BOTH, expand=True)

        # Column headers
        header_row = tk.Frame(container, bg=PALETTE["bg_card"], pady=6, padx=10)
        header_row.pack(fill=tk.X, pady=(0, 4))
        for text, anchor, side in [
            ("Node (→ pointer)", tk.W, tk.LEFT),
            ("Created",          tk.CENTER, tk.LEFT),
            ("Actions",          tk.E, tk.RIGHT),
        ]:
            tk.Label(
                header_row,
                text=text,
                font=self.font_badge,
                bg=PALETTE["bg_card"],
                fg=PALETTE["text_muted"],
                anchor=anchor,
            ).pack(side=side, padx=10)

        # Scrollable canvas
        self._canvas = tk.Canvas(
            container,
            bg=PALETTE["bg_dark"],
            highlightthickness=0,
        )
        scrollbar = tk.Scrollbar(
            container, orient=tk.VERTICAL, command=self._canvas.yview
        )
        self._canvas.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self._canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Inner frame inside the canvas (receives task cards)
        self._inner_frame = tk.Frame(self._canvas, bg=PALETTE["bg_dark"])
        self._canvas_window = self._canvas.create_window(
            (0, 0), window=self._inner_frame, anchor=tk.NW
        )
        self._inner_frame.bind("<Configure>", self._on_frame_configure)
        self._canvas.bind("<Configure>",       self._on_canvas_configure)
        self._canvas.bind("<MouseWheel>",      self._on_mousewheel)

    def _build_status_bar(self) -> None:
        """Bottom bar: node chain visualization and task counters."""
        bar = tk.Frame(self, bg=PALETTE["bg_card"], pady=7, padx=16)
        bar.pack(fill=tk.X, side=tk.BOTTOM)

        self._lbl_chain = tk.Label(
            bar,
            text="head → None",
            font=self.font_mono,
            bg=PALETTE["bg_card"],
            fg=PALETTE["node_arrow"],
            anchor=tk.W,
        )
        self._lbl_chain.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self._lbl_stats = tk.Label(
            bar,
            text="",
            font=self.font_badge,
            bg=PALETTE["bg_card"],
            fg=PALETTE["success"],
            anchor=tk.E,
        )
        self._lbl_stats.pack(side=tk.RIGHT)

    # ── Event handlers ─────────────────────────────────────────────

    def _on_add_task(self) -> None:
        """Append a new node to the end of the linked list."""
        task = self._entry.get().strip()
        if not task:
            messagebox.showwarning("Empty task", "Please enter a task description.")
            return
        self._task_list.append(task)
        self._entry.delete(0, tk.END)
        self._refresh_display()

    def _on_prepend_task(self) -> None:
        """Insert a new node at the head of the linked list."""
        task = self._entry.get().strip()
        if not task:
            messagebox.showwarning("Empty task", "Please enter a task description.")
            return
        self._task_list.prepend(task)
        self._entry.delete(0, tk.END)
        self._refresh_display()

    def _on_delete_task(self, task: str) -> None:
        """Remove the node matching the given task text."""
        deleted = self._task_list.delete(task)
        if deleted:
            self._refresh_display()

    def _on_toggle_task(self, task: str) -> None:
        """Toggle the completed flag of the matching node."""
        self._task_list.toggle_complete(task)
        self._refresh_display()

    def _on_search_change(self, *_args) -> None:
        """Re-render the list whenever the search/filter string changes."""
        self._refresh_display()

    def _on_clear_all(self) -> None:
        """Clear every node from the linked list after user confirmation."""
        if self._task_list.is_empty:
            return
        if messagebox.askyesno("Clear all", "Delete ALL tasks from the list?"):
            self._task_list.clear()
            self._refresh_display()

    def _on_frame_configure(self, _event) -> None:
        """Update the canvas scroll region when inner frame changes size."""
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_canvas_configure(self, event) -> None:
        """Stretch the inner frame to always fill the canvas width."""
        self._canvas.itemconfig(self._canvas_window, width=event.width)

    def _on_mousewheel(self, event) -> None:
        """Scroll the canvas with the mouse wheel."""
        self._canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ── Display refresh ────────────────────────────────────────────

    def _refresh_display(self) -> None:
        """
        Rebuild the task card list from the current linked list state.

        Called after every mutation (add, delete, toggle, clear).
        Applies the active search filter before rendering.
        """
        # Destroy all existing cards
        for widget in self._inner_frame.winfo_children():
            widget.destroy()

        keyword = self._search_var.get().strip()
        nodes = (
            self._task_list.search(keyword)
            if keyword
            else self._task_list.to_list()
        )

        if not nodes:
            self._render_empty_state(keyword)
        else:
            for index, node in enumerate(nodes):
                self._render_task_card(node, index)

        self._update_status_bar()

    def _render_task_card(self, node: Node, index: int) -> None:
        """
        Draw a single task card for the given node.

        Shows the pointer label (→ or head), task text, timestamp,
        and action buttons (complete / delete).

        Parameters
        ----------
        node : Node
            The linked-list node to render.
        index : int
            Zero-based position used to show "head" on the first card.
        """
        is_done = node.completed
        bg = PALETTE["bg_card"]

        card = tk.Frame(
            self._inner_frame,
            bg=bg,
            pady=8,
            padx=12,
            highlightbackground=PALETTE["border"],
            highlightthickness=1,
        )
        card.pack(fill=tk.X, pady=3, padx=2)

        # ── Pointer label ───────────────────────────────────────────
        pointer_text = "head →" if index == 0 else f"  [{index}] →"
        tk.Label(
            card,
            text=pointer_text,
            font=self.font_mono,
            bg=bg,
            fg=PALETTE["node_arrow"],
            width=8,
            anchor=tk.W,
        ).pack(side=tk.LEFT, padx=(0, 6))

        # ── Task text ───────────────────────────────────────────────
        task_font = self.font_done if is_done else self.font_body
        task_color = PALETTE["done_text"] if is_done else PALETTE["text_primary"]

        tk.Label(
            card,
            text=node.task,
            font=task_font,
            bg=bg,
            fg=task_color,
            anchor=tk.W,
            wraplength=340,
            justify=tk.LEFT,
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        # ── Timestamp ───────────────────────────────────────────────
        tk.Label(
            card,
            text=node.created_at,
            font=self.font_mono,
            bg=bg,
            fg=PALETTE["text_muted"],
            width=14,
            anchor=tk.CENTER,
        ).pack(side=tk.LEFT, padx=8)

        # ── Action buttons ──────────────────────────────────────────
        btn_done = tk.Button(
            card,
            text="✓ Done" if not is_done else "↺ Undo",
            font=self.font_badge,
            bg=PALETTE["success"] if not is_done else PALETTE["bg_input"],
            fg=PALETTE["bg_dark"] if not is_done else PALETTE["success"],
            relief=tk.FLAT,
            padx=8,
            pady=3,
            cursor="hand2",
            command=lambda t=node.task: self._on_toggle_task(t),
        )
        btn_done.pack(side=tk.LEFT, padx=(0, 4))

        btn_del = tk.Button(
            card,
            text="✕",
            font=self.font_badge,
            bg=PALETTE["bg_dark"],
            fg=PALETTE["accent"],
            activebackground=PALETTE["accent"],
            activeforeground="white",
            relief=tk.FLAT,
            padx=8,
            pady=3,
            cursor="hand2",
            command=lambda t=node.task: self._on_delete_task(t),
        )
        btn_del.pack(side=tk.LEFT)

    def _render_empty_state(self, keyword: str) -> None:
        """Show a placeholder message when the list is empty or filtered out."""
        if keyword:
            msg = f'No tasks match "{keyword}".'
        else:
            msg = "No pending tasks.\nAdd your first task above ↑"
        tk.Label(
            self._inner_frame,
            text=msg,
            font=self.font_body,
            bg=PALETTE["bg_dark"],
            fg=PALETTE["text_muted"],
            justify=tk.CENTER,
            pady=40,
        ).pack(expand=True)

    def _update_status_bar(self) -> None:
        """
        Refresh the bottom status bar.

        Left side: abbreviated node chain (head → task1 → task2 → None).
        Right side: total / pending / completed counters.
        """
        nodes = self._task_list.to_list()
        total = len(nodes)
        pending = self._task_list.pending_count
        done = total - pending

        # Build the chain string (truncate long task names)
        if nodes:
            labels = ["head"]
            for node in nodes:
                label = node.task[:12] + "…" if len(node.task) > 12 else node.task
                labels.append(label)
            labels.append("None")
            chain = " → ".join(labels)
        else:
            chain = "head → None  (empty list)"

        self._lbl_chain.config(text=chain)
        self._lbl_stats.config(
            text=f"Total: {total}   Pending: {pending}   Done: {done}"
        )

    # ── Demo data ───────────────────────────────────────────────────

    def _seed_demo_tasks(self) -> None:
        """Pre-populate the list with example tasks on first launch."""
        demo_tasks = [
            "Study singly linked list theory",
            "Implement the Node class",
            "Implement the TaskLinkedList class",
            "Build the Tkinter GUI layer",
            "Connect GUI events to the data layer",
            "Test insert at head and at tail",
            "Test delete and traverse operations",
        ]
        for task in demo_tasks:
            self._task_list.append(task)
        # Mark the first two as completed for demonstration
        self._task_list.toggle_complete(demo_tasks[0])
        self._task_list.toggle_complete(demo_tasks[1])
        self._refresh_display()


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    app = TaskManagerApp()
    app.mainloop()