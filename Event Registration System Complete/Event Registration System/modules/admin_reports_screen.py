import customtkinter as ctk
from datetime import datetime
import config
from utils import session, show_error, show_success, format_date, format_currency, get_initials
from db_connector import get_db_connection
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import os

class AdminReportsScreen:
    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.db = get_db_connection()
        self.current_user = session.get_current_user()
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup reports UI"""
        # Main container
        main_frame = ctk.CTkFrame(self.parent, fg_color=config.COLORS['light'])
        main_frame.pack(fill="both", expand=True)
        
        # Sidebar
        self.create_sidebar(main_frame)
        
        # Content area
        content_frame = ctk.CTkFrame(main_frame, fg_color=config.COLORS['light'])
        content_frame.pack(side="right", fill="both", expand=True)
        
        # Header
        self.create_header(content_frame)
        
        # Scrollable content
        scroll_frame = ctk.CTkScrollableFrame(
            content_frame,
            fg_color=config.COLORS['light']
        )
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Report options
        self.create_report_options(scroll_frame)
    
    def create_sidebar(self, parent):
        """Create sidebar with navigation"""
        sidebar = ctk.CTkFrame(
            parent,
            width=250,
            fg_color=config.COLORS['sidebar_bg'],
            corner_radius=0
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        # Logo/Brand section
        brand_frame = ctk.CTkFrame(sidebar, fg_color=config.COLORS['sidebar_bg'])
        brand_frame.pack(fill="x", padx=15, pady=20)
        
        ctk.CTkLabel(
            brand_frame,
            text="🎫 EventConnect",
            font=("Arial", 20, "bold"),
            text_color="white"
        ).pack(anchor="w")
        
        ctk.CTkLabel(
            brand_frame,
            text="Admin Portal",
            font=("Arial", 12),
            text_color="gray"
        ).pack(anchor="w", pady=(5, 0))
        
        # Navigation buttons
        nav_buttons = [
            ("🏠 Dashboard", self.app.show_admin_dashboard, "home"),
            ("👥 Manage Users", self.app.show_manage_users_screen, "users"),
            ("📊 Reports", self.app.show_admin_reports_screen, "reports"),
            ("👤 Profile", self.app.show_profile_screen, "profile"),
        ]
        
        for text, command, key in nav_buttons:
            active = key == "reports"
            
            btn = ctk.CTkButton(
                sidebar,
                text=text,
                command=command,
                fg_color="white" if active else config.COLORS['sidebar_bg'],
                hover_color=config.COLORS['sidebar_hover'],
                text_color=config.COLORS['primary'] if active else "white",
                font=("Arial", 14, "bold" if active else "normal"),
                anchor="w",
                height=45
            )
            btn.pack(fill="x", padx=15, pady=5)
        
        # Logout button at bottom
        ctk.CTkButton(
            sidebar,
            text="➜ Logout",
            command=self.app.logout,
            fg_color=config.COLORS['sidebar_bg'],
            hover_color=config.COLORS['danger'],
            text_color="white",
            font=("Arial", 14),
            anchor="w",
            height=45
        ).pack(side="bottom", fill="x", padx=15, pady=30)
    
    def create_header(self, parent):
        """Create header section"""
        header_frame = ctk.CTkFrame(parent, fg_color="white", height=80)
        header_frame.pack(fill="x", padx=20, pady=20)
        header_frame.pack_propagate(False)
        
        # Title
        ctk.CTkLabel(
            header_frame,
            text="System Reports 📊",
            font=("Arial", 24, "bold"),
            text_color=config.COLORS['primary']
        ).pack(side="left", padx=20, pady=20)
        
        # Subtitle
        ctk.CTkLabel(
            header_frame,
            text="Generate comprehensive PDF reports",
            font=("Arial", 12),
            text_color="gray"
        ).pack(side="left", padx=(0, 20))
    
    def create_report_options(self, parent):
        """Create report generation options"""
        # Events Report
        self.create_report_card(
            parent,
            "📅 Events Report",
            "Comprehensive report of all events with status, dates, and capacity details",
            self.generate_events_report,
            config.COLORS['primary']
        )
        
        # Users Report
        self.create_report_card(
            parent,
            "👥 Users Report",
            "Complete list of all registered users with roles and status information",
            self.generate_users_report,
            config.COLORS['info']
        )
        
        # Registrations Report
        self.create_report_card(
            parent,
            "📋 Registrations Report",
            "Detailed report of all event registrations with attendee information",
            self.generate_registrations_report,
            config.COLORS['success']
        )
        
        # Revenue Report
        self.create_report_card(
            parent,
            "💰 Revenue Report",
            "Financial report showing revenue breakdown and total earnings across events",
            self.generate_revenue_report,
            config.COLORS['warning']
        )
    
    def create_report_card(self, parent, title, description, command, color):
        """Create a report card"""
        card = ctk.CTkFrame(parent, fg_color="white", corner_radius=15)
        card.pack(fill="x", pady=10)
        
        content = ctk.CTkFrame(card, fg_color="white")
        content.pack(fill="both", expand=True, padx=30, pady=25)
        
        # Icon and title row
        top_row = ctk.CTkFrame(content, fg_color="white")
        top_row.pack(fill="x", pady=(0, 10))
        
        # Icon
        icon_text = title.split()[0]  # Get emoji
        icon_label = ctk.CTkLabel(
            top_row,
            text=icon_text,
            font=("Arial", 28),
            fg_color=color,
            width=55,
            height=55,
            corner_radius=10
        )
        icon_label.pack(side="left", padx=(0, 15))
        
        # Title
        ctk.CTkLabel(
            top_row,
            text=title,
            font=("Arial", 18, "bold"),
            text_color=config.COLORS['text'],
            anchor="w"
        ).pack(side="left", fill="x", expand=True)
        
        # Description
        ctk.CTkLabel(
            content,
            text=description,
            font=("Arial", 12),
            text_color="gray",
            anchor="w",
            wraplength=700
        ).pack(fill="x", pady=(0, 15))
        
        # Generate button
        ctk.CTkButton(
            content,
            text="📥 Generate & Download PDF",
            fg_color=color,
            hover_color=config.COLORS['primary_hover'],
            font=("Arial", 13, "bold"),
            height=42,
            width=240,
            command=command
        ).pack(anchor="w")
    
    def create_pdf_header(self, canvas, doc, report_title):
        """Create PDF header with logo and metadata"""
        canvas.saveState()
        
        # Header background
        canvas.setFillColorRGB(0.12, 0.5, 0.55)  # Teal color
        canvas.rect(0, doc.height + doc.topMargin - 0.5*inch, doc.width + 2*doc.leftMargin, inch, fill=True, stroke=False)
        
        # Title
        canvas.setFillColorRGB(1, 1, 1)  # White text
        canvas.setFont('Helvetica-Bold', 20)
        canvas.drawString(doc.leftMargin, doc.height + doc.topMargin, "🎫 EventConnect")
        
        # Report title
        canvas.setFont('Helvetica', 14)
        canvas.drawString(doc.leftMargin, doc.height + doc.topMargin - 0.3*inch, report_title)
        
        # Generation date
        canvas.setFont('Helvetica', 10)
        date_str = datetime.now().strftime("%B %d, %Y at %I:%M %p")
        canvas.drawRightString(
            doc.width + doc.leftMargin,
            doc.height + doc.topMargin - 0.3*inch,
            f"Generated: {date_str}"
        )
        
        canvas.restoreState()
    
    def create_pdf_footer(self, canvas, doc, page_num):
        """Create PDF footer"""
        canvas.saveState()
        canvas.setFont('Helvetica', 9)
        canvas.setFillColorRGB(0.5, 0.5, 0.5)
        canvas.drawString(
            doc.leftMargin,
            0.5*inch,
            f"EventConnect Admin Reports"
        )
        canvas.drawRightString(
            doc.width + doc.leftMargin,
            0.5*inch,
            f"Page {page_num}"
        )
        canvas.restoreState()
    
    def generate_events_report(self):
        """Generate events report as PDF"""
        try:
            events = self.db.get_all_events()
            
            if not events:
                show_error("No Data", "No events found to generate report")
                return
            

            filename = f"admin_events_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            export_dir = 'reports_exports'
            os.makedirs(export_dir, exist_ok=True)
            filepath = os.path.join(export_dir, filename)
            
            # Create PDF
            doc = SimpleDocTemplate(filepath, pagesize=letter,
                                   topMargin=1.2*inch, bottomMargin=0.75*inch)
            
            # Container for PDF elements
            elements = []
            styles = getSampleStyleSheet()
            
            # Title style
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1F7A8C'),
                spaceAfter=30,
                alignment=TA_CENTER
            )
            
            # Add title
            elements.append(Paragraph("Events Report", title_style))
            elements.append(Spacer(1, 0.3*inch))
            
            # Summary section
            summary_style = ParagraphStyle(
                'Summary',
                parent=styles['Normal'],
                fontSize=11,
                spaceAfter=20
            )
            
            published_count = len([e for e in events if e.get('status') == 'Published'])
            elements.append(Paragraph(f"<b>Total Events:</b> {len(events)}", summary_style))
            elements.append(Paragraph(f"<b>Published Events:</b> {published_count}", summary_style))
            elements.append(Paragraph(f"<b>Report Generated:</b> {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", summary_style))
            elements.append(Spacer(1, 0.3*inch))
            
            # Table data
            table_data = [['Event Name', 'Status', 'Category', 'Start Date', 'Location', 'Capacity']]
            
            for event in events:
                table_data.append([
                    event.get('event_name', 'N/A')[:30],
                    event.get('status', 'N/A'),
                    event.get('category', 'N/A'),
                    format_date(event.get('start_date'), 'display_short'),
                    event.get('location', 'N/A')[:25],
                    str(event.get('capacity', 0))
                ])
            
            # Create table
            table = Table(table_data, colWidths=[2.2*inch, 0.9*inch, 1*inch, 1*inch, 1.8*inch, 0.6*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1F7A8C')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F9FAFB')]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            elements.append(table)
            
            # Build PDF
            doc.build(elements,
                     onFirstPage=lambda c, d: self.create_pdf_header(c, d, "Events Report"),
                     onLaterPages=lambda c, d: self.create_pdf_header(c, d, "Events Report"))
            
            show_success(
                "Report Generated",
                f"Events report generated successfully!\n\nTotal Events: {len(events)}\nPublished: {published_count}\n\nSaved to: {filepath}"
            )
                
        except Exception as e:
            show_error("Error", f"An error occurred: {str(e)}")
    
    def generate_users_report(self):
        """Generate users report as PDF"""
        try:
            users = self.db.get_all_users()
            
            if not users:
                show_error("No Data", "No users found to generate report")
                return
            
            # Create PDF filename
            filename = f"admin_users_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            export_dir = 'reports_exports'
            os.makedirs(export_dir, exist_ok=True)
            filepath = os.path.join(export_dir, filename)
            # Create PDF
            doc = SimpleDocTemplate(filepath, pagesize=letter,
                                   topMargin=1.2*inch, bottomMargin=0.75*inch)
            
            elements = []
            styles = getSampleStyleSheet()
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1F7A8C'),
                spaceAfter=30,
                alignment=TA_CENTER
            )
            
            elements.append(Paragraph("Users Report", title_style))
            elements.append(Spacer(1, 0.3*inch))
            
            # Summary
            summary_style = ParagraphStyle('Summary', parent=styles['Normal'], fontSize=11, spaceAfter=20)
            
            admins = len([u for u in users if u.get('role') == 'Admin'])
            coordinators = len([u for u in users if u.get('role') == 'Coordinator'])
            attendees = len([u for u in users if u.get('role') == 'Attendee'])
            
            elements.append(Paragraph(f"<b>Total Users:</b> {len(users)}", summary_style))
            elements.append(Paragraph(f"<b>Admins:</b> {admins} | <b>Coordinators:</b> {coordinators} | <b>Attendees:</b> {attendees}", summary_style))
            elements.append(Paragraph(f"<b>Report Generated:</b> {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", summary_style))
            elements.append(Spacer(1, 0.3*inch))
            
            # Table
            table_data = [['Name', 'Email', 'Role', 'Organization', 'Status']]
            
            for user in users:
                full_name = f"{user.get('first_name', '')} {user.get('last_name', '')}"
                table_data.append([
                    full_name[:25],
                    user.get('email', 'N/A')[:30],
                    user.get('role', 'N/A'),
                    user.get('organization', 'N/A')[:20] if user.get('organization') else 'N/A',
                    'Active' if user.get('is_active', True) else 'Inactive'
                ])
            
            table = Table(table_data, colWidths=[1.8*inch, 2.2*inch, 1.2*inch, 1.5*inch, 0.8*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3B82F6')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F9FAFB')]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            elements.append(table)
            
            doc.build(elements,
                     onFirstPage=lambda c, d: self.create_pdf_header(c, d, "Users Report"),
                     onLaterPages=lambda c, d: self.create_pdf_header(c, d, "Users Report"))
            
            show_success(
                "Report Generated",
                f"Users report generated successfully!\n\nTotal Users: {len(users)}\nAdmins: {admins} | Coordinators: {coordinators} | Attendees: {attendees}\n\nSaved to: {filepath}"
            )
                
        except Exception as e:
            show_error("Error", f"An error occurred: {str(e)}")
    
    def generate_registrations_report(self):
        """Generate registrations report as PDF"""
        try:
            events = self.db.get_all_events()
            
            if not events:
                show_error("No Data", "No events found")
                return
            
            # Collect all registrations
            all_registrations = []
            for event in events:
                registrations = self.db.get_registrations_by_event(event.get('event_id'))
                if registrations:
                    for reg in registrations:
                        reg['event_name'] = event.get('event_name')
                        all_registrations.append(reg)
            
            if not all_registrations:
                show_error("No Data", "No registrations found")
                return
            
            # Create PDF
            filename = f"admin_registrations_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            export_dir = 'reports_exports'
            os.makedirs(export_dir, exist_ok=True)
            filepath = os.path.join(export_dir, filename)

            doc = SimpleDocTemplate(filepath, pagesize=letter,
                                   topMargin=1.2*inch, bottomMargin=0.75*inch)
            
            elements = []
            styles = getSampleStyleSheet()
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1F7A8C'),
                spaceAfter=30,
                alignment=TA_CENTER
            )
            
            elements.append(Paragraph("Registrations Report", title_style))
            elements.append(Spacer(1, 0.3*inch))
            
            # Summary
            summary_style = ParagraphStyle('Summary', parent=styles['Normal'], fontSize=11, spaceAfter=20)
            confirmed = len([r for r in all_registrations if r.get('status') == 'Confirmed'])
            
            elements.append(Paragraph(f"<b>Total Registrations:</b> {len(all_registrations)}", summary_style))
            elements.append(Paragraph(f"<b>Confirmed:</b> {confirmed}", summary_style))
            elements.append(Paragraph(f"<b>Report Generated:</b> {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", summary_style))
            elements.append(Spacer(1, 0.3*inch))
            
            # Table
            table_data = [['Event', 'Attendee', 'Email', 'Status', 'Date']]
            
            for reg in all_registrations[:50]:  # Limit to 50 for PDF size
                full_name = f"{reg.get('first_name', '')} {reg.get('last_name', '')}"
                table_data.append([
                    reg.get('event_name', 'N/A')[:25],
                    full_name[:20],
                    reg.get('email', 'N/A')[:28],
                    reg.get('status', 'N/A'),
                    format_date(reg.get('registered_at'), 'display_short')
                ])
            
            table = Table(table_data, colWidths=[2*inch, 1.5*inch, 2*inch, 0.9*inch, 1.1*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10B981')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F9FAFB')]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            elements.append(table)
            
            if len(all_registrations) > 50:
                elements.append(Spacer(1, 0.2*inch))
                elements.append(Paragraph(f"<i>Note: Showing first 50 of {len(all_registrations)} registrations</i>", styles['Normal']))
            
            doc.build(elements,
                     onFirstPage=lambda c, d: self.create_pdf_header(c, d, "Registrations Report"),
                     onLaterPages=lambda c, d: self.create_pdf_header(c, d, "Registrations Report"))
            
            show_success(
                "Report Generated",
                f"Registrations report generated successfully!\n\nTotal Registrations: {len(all_registrations)}\nConfirmed: {confirmed}\n\nSaved to: {filepath}"
            )
                
        except Exception as e:
            show_error("Error", f"An error occurred: {str(e)}")
    
    def generate_revenue_report(self):
        """Generate revenue report as PDF"""
        try:
            events = self.db.get_all_events()
            
            if not events:
                show_error("No Data", "No events found")
                return
            
            # Collect revenue data
            revenue_data = []
            total_revenue = 0
            
            for event in events:
                registrations = self.db.get_registrations_by_event(event.get('event_id'))
                if registrations:
                    confirmed_regs = [r for r in registrations if r.get('status') == 'Confirmed']
                    event_revenue = sum(float(r.get('total_amount', 0)) for r in confirmed_regs)
                    
                    revenue_data.append({
                        'event_name': event.get('event_name'),
                        'registrations': len(confirmed_regs),
                        'revenue': event_revenue
                    })
                    
                    total_revenue += event_revenue
            
            if not revenue_data:
                show_error("No Data", "No revenue data found")
                return
            
            # Create PDF
            filename = f"admin_revenue_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            export_dir = 'reports_exports'
            os.makedirs(export_dir, exist_ok=True)
            filepath = os.path.join(export_dir, filename)
            
            doc = SimpleDocTemplate(filepath, pagesize=letter,
                                   topMargin=1.2*inch, bottomMargin=0.75*inch)
            
            elements = []
            styles = getSampleStyleSheet()
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#1F7A8C'),
                spaceAfter=30,
                alignment=TA_CENTER
            )
            
            elements.append(Paragraph("Revenue Report", title_style))
            elements.append(Spacer(1, 0.3*inch))
            
            # Summary
            summary_style = ParagraphStyle('Summary', parent=styles['Normal'], fontSize=11, spaceAfter=20)
            total_regs = sum(r['registrations'] for r in revenue_data)
            
            elements.append(Paragraph(f"<b>Total Revenue:</b> {format_currency(total_revenue)}", summary_style))
            elements.append(Paragraph(f"<b>Total Confirmed Registrations:</b> {total_regs}", summary_style))
            elements.append(Paragraph(f"<b>Report Generated:</b> {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", summary_style))
            elements.append(Spacer(1, 0.3*inch))
            
            # Table
            table_data = [['Event Name', 'Registrations', 'Revenue']]
            
            for data in revenue_data:
                table_data.append([
                    data['event_name'][:40],
                    str(data['registrations']),
                    format_currency(data['revenue'])
                ])
            
            # Add total row
            table_data.append(['TOTAL', str(total_regs), format_currency(total_revenue)])
            
            table = Table(table_data, colWidths=[4*inch, 1.5*inch, 2*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F59E0B')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (0, -1), 'LEFT'),
                ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -2), colors.white),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#FEF3C7')),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#F9FAFB')]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]))
            
            elements.append(table)
            
            doc.build(elements,
                     onFirstPage=lambda c, d: self.create_pdf_header(c, d, "Revenue Report"),
                     onLaterPages=lambda c, d: self.create_pdf_header(c, d, "Revenue Report"))
            
            show_success(
                "Report Generated",
                f"Revenue report generated successfully!\n\nTotal Revenue: {format_currency(total_revenue)}\nTotal Registrations: {total_regs}\n\nSaved to: {filepath}"
            )
                
        except Exception as e:
            show_error("Error", f"An error occurred: {str(e)}")