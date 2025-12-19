from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QDateEdit, QPushButton, QTextEdit, QFileDialog, QMessageBox
from PyQt6.QtCore import QDate
from database.db import get_conn_cursor  # ADD THIS IMPORT


class AdminReports(QWidget):
    def __init__(self):
        super().__init__()
        self.transactions = []  # backup in-memory storage
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        title = QLabel('Sales Reports')
        layout.addWidget(title)

        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        btn_view = QPushButton('View')
        btn_export = QPushButton('Export CSV')
        btn_view.clicked.connect(self.view_for_date)
        btn_export.clicked.connect(self.export_csv)
        h = QVBoxLayout()
        h.addWidget(self.date_edit)
        h.addWidget(btn_view)
        h.addWidget(btn_export)
        layout.addLayout(h)

        self.output = QTextEdit()
        layout.addWidget(self.output)

    def view_for_date(self):
        d = self.date_edit.date().toPyDate()
        try:
            with get_conn_cursor() as (conn, cur):
                # FIXED QUERY: Using cashier column from sales table
                cur.execute("""
                    SELECT s.* 
                    FROM sales s 
                    WHERE DATE(s.created_at) = %s 
                    ORDER BY s.created_at DESC
                """, (d,))
                sales = cur.fetchall()

                lines = []
                total = 0.0
                transaction_count = 0

                for sale in sales:
                    time_str = sale['created_at'].strftime('%H:%M:%S')
                    cashier_name = sale['cashier'] or 'Unknown'
                    total_amount = float(sale['total'])

                    # Add payment method if column exists (graceful handling)
                    payment_info = ""
                    if 'payment_method' in sale and sale['payment_method']:
                        payment_info = f" | {sale['payment_method']}"

                    lines.append(f"{time_str} | {cashier_name} | ${total_amount:.2f}{payment_info}")
                    total += total_amount
                    transaction_count += 1

                report_text = '\n'.join(lines) + f"\n\n"
                report_text += f"Total Sales: ${total:.2f}\n"
                report_text += f"Transactions: {transaction_count}\n"
                if transaction_count > 0:
                    report_text += f"Average Sale: ${total / transaction_count:.2f}"
                else:
                    report_text += "Average Sale: $0.00"

                self.output.setPlainText(report_text)
        except Exception as e:
            self.output.setPlainText(f"Error loading report: {str(e)}")

    def export_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, 'Save CSV', '', 'CSV Files (*.csv)')
        if not path:
            return

        d = self.date_edit.date().toPyDate()
        try:
            with get_conn_cursor() as (conn, cur):
                # FIXED QUERY
                cur.execute("""
                    SELECT s.* 
                    FROM sales s 
                    WHERE DATE(s.created_at) = %s 
                    ORDER BY s.created_at DESC
                """, (d,))
                sales = cur.fetchall()

                with open(path, 'w', newline='') as f:
                    import csv
                    w = csv.writer(f)
                    # Write headers matching your schema
                    headers = ['datetime', 'cashier', 'total', 'sale_id']
                    # Add payment method if column exists in first sale
                    if sales and 'payment_method' in sales[0]:
                        headers.append('payment_method')
                    w.writerow(headers)

                    for sale in sales:
                        row = [
                            sale['created_at'].isoformat(),
                            sale['cashier'] or 'Unknown',
                            f"{sale['total']:.2f}",
                            sale['id']
                        ]
                        # Add payment method if column exists
                        if 'payment_method' in sale:
                            row.append(sale['payment_method'])
                        w.writerow(row)

                QMessageBox.information(self, 'Success', f'Report exported to {path}')
        except Exception as e:
            QMessageBox.warning(self, 'Error', f'Failed to export: {str(e)}')