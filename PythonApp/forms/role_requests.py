
import customtkinter as ctk
from tkinter import ttk, messagebox

from ..services import (
    get_role_requests,
    review_role_request,
    require_role
)


class RoleRequestsForm(ctk.CTkFrame):

    def __init__(self, parent, session):
        require_role(session, "Admin")

        super().__init__(
            parent,
            fg_color="#14243C",
            corner_radius=12
        )

        self.session = session
        self.requests = {}
        self.pack(fill="both", expand=True)

        self.build_ui()
        self.refresh_requests()

    def build_ui(self):
        toolbar = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        toolbar.pack(fill="x", padx=20, pady=15)

        ctk.CTkLabel(
            toolbar,
            text="Role Upgrade Requests",
            font=("Segoe UI", 19, "bold")
        ).pack(side="left")

        ctk.CTkButton(
            toolbar,
            text="Refresh",
            width=100,
            command=self.refresh_requests
        ).pack(side="right")

        table_frame = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        table_frame.pack(
            fill="both", expand=True,
            padx=15, pady=10
        )

        columns = (
            "id",
            "username",
            "current_role",
            "requested_role",
            "status",
            "date",
            "reason",
            "comments"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
            style="SRMS.Treeview"
        )

        headings = [
            ("id", "ID", 50),
            ("username", "Username", 100),
            ("current_role", "Current Role", 100),
            ("requested_role", "Requested Role", 120),
            ("status", "Status", 90),
            ("date", "Request Date", 160),
            ("reason", "Reason", 220),
            ("comments", "Comments", 200)
        ]

        for column, title, width in headings:
            self.table.heading(column, text=title)
            self.table.column(
                column,
                width=width,
                minwidth=width,
                stretch=False
            )

        vertical_scroll = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        horizontal_scroll = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.table.xview
        )

        self.table.configure(
            yscrollcommand=vertical_scroll.set,
            xscrollcommand=horizontal_scroll.set
        )

        vertical_scroll.pack(side="right", fill="y")
        horizontal_scroll.pack(side="bottom", fill="x")

        self.table.pack(
            side="left", fill="both", expand=True
        )

        self.table.tag_configure(
            "Pending", foreground="#FBBF24"
        )

        self.table.tag_configure(
            "Approved", foreground="#4ADE80"
        )

        self.table.tag_configure(
            "Rejected", foreground="#F87171"
        )

        self.table.bind(
            "<Double-1>", self.show_details
        )

        self.status_label = ctk.CTkLabel(
            self,
            text="",
            text_color="#94A3B8"
        )
        self.status_label.pack(pady=5)

        actions = ctk.CTkFrame(
            self, fg_color="transparent"
        )
        actions.pack(pady=15)

        ctk.CTkButton(
            actions,
            text="View Details",
            height=42,
            command=self.show_details
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            actions,
            text="Approve Request",
            fg_color="#15803D",
            hover_color="#166534",
            height=42,
            command=lambda: self.review("Approved")
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            actions,
            text="Reject Request",
            fg_color="#B91C1C",
            hover_color="#991B1B",
            height=42,
            command=lambda: self.review("Rejected")
        ).pack(side="left", padx=10)

    def refresh_requests(self):
        try:
            require_role(self.session, "Admin")

            requests = get_role_requests(self.session)

            self.requests.clear()

            for item in self.table.get_children():
                self.table.delete(item)

            for request in requests:
                request_id = int(request[0])

                self.requests[request_id] = tuple(request)

                values = (
                    request[0],
                    request[1],
                    request[2],
                    request[3],
                    request[4],
                    str(request[5])[:19],
                    request[6] or "-",
                    request[7] or "-"
                )

                self.table.insert(
                    "",
                    "end",
                    values=values,
                    tags=(request[4],)
                )

            pending = sum(
                r[4] == "Pending" for r in requests
            )

            self.status_label.configure(
                text=f"Total: {len(requests)} | Pending: {pending}"
            )

        except Exception as error:
            print(error)

            messagebox.showerror(
                "Error",
                "Unable to retrieve role requests."
            )

    def show_details(self, event=None):
        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a role request first."
            )
            return

        try:
            require_role(self.session, "Admin")

            values = self.table.item(
                selected[0], "values"
            )

            request_id = int(values[0])
            request = self.requests[request_id]

            window = ctk.CTkToplevel(self)
            window.title("Role Request Details")
            window.geometry("600x550")
            window.transient(self.winfo_toplevel())
            window.grab_set()

            ctk.CTkLabel(
                window,
                text=f"Request #{request_id}",
                font=("Segoe UI", 22, "bold")
            ).pack(pady=15)

            details = (
                f"Username: {request[1]}\n"
                f"Current Role: {request[2]}\n"
                f"Requested Role: {request[3]}\n"
                f"Status: {request[4]}\n"
                f"Request Date: {str(request[5])[:19]}"
            )

            ctk.CTkLabel(
                window,
                text=details,
                justify="left",
                font=("Segoe UI", 14)
            ).pack(pady=10, padx=20, anchor="w")

            ctk.CTkLabel(
                window,
                text="Reason / Justification",
                font=("Segoe UI", 15, "bold")
            ).pack(pady=5)

            reason_box = ctk.CTkTextbox(
                window,
                height=100,
                wrap="word"
            )
            reason_box.pack(fill="x", padx=25)

            reason_box.insert(
                "1.0",
                request[6] or "No reason recorded."
            )
            reason_box.configure(state="disabled")

            ctk.CTkLabel(
                window,
                text="Additional Comments",
                font=("Segoe UI", 15, "bold")
            ).pack(pady=5)

            comments_box = ctk.CTkTextbox(
                window,
                height=90,
                wrap="word"
            )
            comments_box.pack(fill="x", padx=25)

            comments_box.insert(
                "1.0",
                request[7] or "No comments provided."
            )
            comments_box.configure(state="disabled")

            ctk.CTkButton(
                window,
                text="Close",
                command=window.destroy
            ).pack(pady=15)

        except Exception as error:
            print(error)

            messagebox.showerror(
                "Error",
                "Unable to display request details."
            )

    def review(self, decision):
        selected = self.table.selection()

        if not selected:
            messagebox.showwarning(
                "No Selection",
                "Please select a role request first."
            )
            return

        values = self.table.item(
            selected[0], "values"
        )

        request_id = int(values[0])
        status = values[4]

        if status != "Pending":
            messagebox.showwarning(
                "Invalid Request",
                "Only pending requests can be reviewed."
            )
            return

        action = (
            "approve" if decision == "Approved"
            else "reject"
        )

        confirmed = messagebox.askyesno(
            "Confirm Decision",
            f"Are you sure you want to {action} "
            f"request #{request_id}?"
        )

        if not confirmed:
            return

        try:
            require_role(self.session, "Admin")

            review_role_request(
                self.session,
                request_id,
                decision
            )

            messagebox.showinfo(
                "Success",
                f"Request {decision.lower()} successfully."
            )

            self.refresh_requests()

        except Exception as error:
            print(error)

            messagebox.showerror(
                "Review Failed",
                "Unable to process the role request."
            )
