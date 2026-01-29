"""
Periodic Table GUI - Interactive Periodic Table for Element Selection
Tkinter-based interface matching the standard periodic table layout
"""

import tkinter as tk
from tkinter import ttk, font as tkfont
from config.periodic_table_data import (
    PERIODIC_TABLE, ELEMENT_CATEGORIES, 
    get_electron_config_string, CPK_COLORS
)


class PeriodicTableWindow:
    """
    Interactive Periodic Table GUI Window
    Displays all 118 elements in standard periodic table layout
    Allows clicking to select elements
    """
    
    def __init__(self, parent=None, on_select_callback=None):
        """
        Initialize Periodic Table Window
        
        Args:
            parent: Parent tkinter window (None for standalone)
            on_select_callback: Function to call when element is selected
                               Signature: callback(symbol, element_data)
        """
        self.on_select_callback = on_select_callback
        self.selected_element = None
        self.element_buttons = {}
        
        # Create window
        if parent:
            self.window = tk.Toplevel(parent)
        else:
            self.window = tk.Tk()
        
        self.window.title("Periodic Table of Elements")
        self.window.configure(bg='#f0f0f0')
        
        # Calculate window size based on screen
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        
        # Window dimensions
        self.cell_width = 55
        self.cell_height = 55
        self.padding = 2
        
        # Calculate total size needed
        total_width = min(18 * (self.cell_width + self.padding) + 280, screen_width - 50)
        total_height = min(11 * (self.cell_height + self.padding) + 200, screen_height - 100)
        
        # Center window
        x = (screen_width - total_width) // 2
        y = (screen_height - total_height) // 2 - 30
        
        self.window.geometry(f"{total_width}x{total_height}+{x}+{y}")
        self.window.minsize(800, 600)
        
        self._create_gui()
    
    def _create_gui(self):
        """Create the periodic table GUI"""
        # Main container
        main_frame = ttk.Frame(self.window)
        main_frame.pack(fill='both', expand=True, padx=5, pady=5)
        
        # Title
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill='x', pady=(0, 10))
        
        title_label = tk.Label(
            title_frame, 
            text="PERIODIC TABLE OF ELEMENTS",
            font=('Arial', 16, 'bold'),
            bg='#f0f0f0',
            fg='#333333'
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Click on an element to view its Bohr model",
            font=('Arial', 10),
            bg='#f0f0f0',
            fg='#666666'
        )
        subtitle_label.pack()
        
        # Content area with horizontal scroll
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill='both', expand=True)
        
        # Create canvas for scrolling
        canvas = tk.Canvas(content_frame, bg='#f0f0f0', highlightthickness=0)
        h_scrollbar = ttk.Scrollbar(content_frame, orient='horizontal', command=canvas.xview)
        v_scrollbar = ttk.Scrollbar(content_frame, orient='vertical', command=canvas.yview)
        
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(xscrollcommand=h_scrollbar.set, yscrollcommand=v_scrollbar.set)
        
        # Pack scrollbars and canvas
        h_scrollbar.pack(side='bottom', fill='x')
        v_scrollbar.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        
        # Bind mouse wheel
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        def _on_shift_mousewheel(event):
            canvas.xview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        canvas.bind_all("<Shift-MouseWheel>", _on_shift_mousewheel)
        
        # Table frame inside scrollable area
        table_frame = ttk.Frame(scrollable_frame)
        table_frame.pack(padx=10, pady=10)
        
        # Create period labels (rows 1-7)
        for period in range(1, 8):
            row = period
            label = tk.Label(
                table_frame,
                text=str(period),
                font=('Arial', 10, 'bold'),
                width=2,
                bg='#f0f0f0'
            )
            label.grid(row=row, column=0, padx=2, pady=2)
        
        # Create group labels (columns 1-18)
        group_labels = ['IA', 'IIA', '', '', '', '', '', '', '', '', '', '', 
                        'IIIA', 'IVA', 'VA', 'VIA', 'VIIA', 'VIIIA']
        for col, label_text in enumerate(group_labels, 1):
            if label_text:
                label = tk.Label(
                    table_frame,
                    text=label_text,
                    font=('Arial', 8, 'bold'),
                    bg='#f0f0f0'
                )
                label.grid(row=0, column=col, padx=2, pady=2)
        
        # Add transition metal group labels (IIIB - IIB)
        trans_labels = ['IIIB', 'IVB', 'VB', 'VIB', 'VIIB', 'VIIIB', 'VIIIB', 'VIIIB', 'IB', 'IIB']
        for col, label_text in enumerate(trans_labels, 3):
            label = tk.Label(
                table_frame,
                text=label_text,
                font=('Arial', 7),
                bg='#f0f0f0',
                fg='#888888'
            )
            label.grid(row=0, column=col, padx=2, pady=2, sticky='s')
        
        # Create element buttons
        for symbol, data in PERIODIC_TABLE.items():
            atomic_num, name, mass, electron_config, category, row, col = data
            
            # Adjust row for lanthanides and actinides display
            display_row = row
            if row == 9:  # Lanthanides
                display_row = 9
            elif row == 10:  # Actinides
                display_row = 10
            
            # Get category color
            bg_color = ELEMENT_CATEGORIES.get(category, '#E8E8E8')
            
            # Create element button
            btn_frame = tk.Frame(
                table_frame,
                bg=bg_color,
                relief='raised',
                borderwidth=1,
                width=self.cell_width,
                height=self.cell_height
            )
            btn_frame.grid(row=display_row, column=col, padx=1, pady=1)
            btn_frame.grid_propagate(False)
            
            # Atomic number label
            num_label = tk.Label(
                btn_frame,
                text=str(atomic_num),
                font=('Arial', 7),
                bg=bg_color,
                anchor='nw'
            )
            num_label.pack(side='top', fill='x', padx=2)
            
            # Symbol label (main)
            symbol_label = tk.Label(
                btn_frame,
                text=symbol,
                font=('Arial', 14, 'bold'),
                bg=bg_color
            )
            symbol_label.pack()
            
            # Mass label
            mass_label = tk.Label(
                btn_frame,
                text=f"{mass:.2f}" if isinstance(mass, float) else str(mass),
                font=('Arial', 6),
                bg=bg_color
            )
            mass_label.pack(side='bottom', pady=(0, 2))
            
            # Store button reference
            self.element_buttons[symbol] = {
                'frame': btn_frame,
                'labels': [num_label, symbol_label, mass_label],
                'bg_color': bg_color
            }
            
            # Bind click events
            for widget in [btn_frame, num_label, symbol_label, mass_label]:
                widget.bind('<Button-1>', lambda e, s=symbol: self._on_element_click(s))
                widget.bind('<Enter>', lambda e, s=symbol: self._on_element_hover(s, True))
                widget.bind('<Leave>', lambda e, s=symbol: self._on_element_hover(s, False))
        
        # Add Lanthanide/Actinide labels
        la_label = tk.Label(
            table_frame,
            text="* Lanthanides",
            font=('Arial', 8),
            bg='#FFBFFF',
            padx=5
        )
        la_label.grid(row=9, column=1, columnspan=2, sticky='e', padx=2, pady=2)
        
        ac_label = tk.Label(
            table_frame,
            text="** Actinides",
            font=('Arial', 8),
            bg='#FF99CC',
            padx=5
        )
        ac_label.grid(row=10, column=1, columnspan=2, sticky='e', padx=2, pady=2)
        
        # Add reference markers in main table (row 6, col 3 and row 7, col 3)
        la_ref = tk.Label(
            table_frame,
            text="*",
            font=('Arial', 10, 'bold'),
            bg='#FFBFFF',
            width=5
        )
        la_ref.grid(row=6, column=3, padx=1, pady=1)
        
        ac_ref = tk.Label(
            table_frame,
            text="**",
            font=('Arial', 10, 'bold'),
            bg='#FF99CC',
            width=5
        )
        ac_ref.grid(row=7, column=3, padx=1, pady=1)
        
        # Add gap row between main table and lanthanides/actinides
        gap_label = tk.Label(table_frame, text="", bg='#f0f0f0', height=1)
        gap_label.grid(row=8, column=0, columnspan=19)
        
        # Element info panel
        self._create_info_panel(main_frame)
        
        # Legend panel
        self._create_legend_panel(main_frame)
    
    def _create_info_panel(self, parent):
        """Create element information panel"""
        info_frame = ttk.LabelFrame(parent, text="Element Information", padding=10)
        info_frame.pack(fill='x', pady=10)
        
        # Create info display
        self.info_labels = {}
        
        info_grid = ttk.Frame(info_frame)
        info_grid.pack(fill='x')
        
        # Row 1: Symbol, Name, Atomic Number
        row1 = ttk.Frame(info_grid)
        row1.pack(fill='x', pady=2)
        
        self.info_labels['symbol'] = tk.Label(
            row1, text="--", font=('Arial', 24, 'bold'), width=5
        )
        self.info_labels['symbol'].pack(side='left', padx=10)
        
        name_frame = ttk.Frame(row1)
        name_frame.pack(side='left', padx=20)
        
        self.info_labels['name'] = tk.Label(
            name_frame, text="Select an element", font=('Arial', 14)
        )
        self.info_labels['name'].pack(anchor='w')
        
        self.info_labels['atomic_num'] = tk.Label(
            name_frame, text="", font=('Arial', 10)
        )
        self.info_labels['atomic_num'].pack(anchor='w')
        
        # Row 2: Mass, Category
        row2 = ttk.Frame(info_grid)
        row2.pack(fill='x', pady=2)
        
        self.info_labels['mass'] = tk.Label(
            row2, text="", font=('Arial', 10)
        )
        self.info_labels['mass'].pack(side='left', padx=10)
        
        self.info_labels['category'] = tk.Label(
            row2, text="", font=('Arial', 10)
        )
        self.info_labels['category'].pack(side='left', padx=20)
        
        # Row 3: Electron Configuration
        row3 = ttk.Frame(info_grid)
        row3.pack(fill='x', pady=2)
        
        self.info_labels['electron_config'] = tk.Label(
            row3, text="", font=('Arial', 10), wraplength=400
        )
        self.info_labels['electron_config'].pack(side='left', padx=10)
    
    def _create_legend_panel(self, parent):
        """Create color legend panel"""
        legend_frame = ttk.LabelFrame(parent, text="Color Legend", padding=5)
        legend_frame.pack(fill='x', pady=5)
        
        legend_grid = ttk.Frame(legend_frame)
        legend_grid.pack()
        
        categories = [
            ('alkali_metal', 'Alkali Metal'),
            ('alkaline_earth', 'Alkaline Earth'),
            ('transition_metal', 'Transition Metal'),
            ('post_transition', 'Post-transition'),
            ('metalloid', 'Metalloid'),
            ('nonmetal', 'Nonmetal'),
            ('halogen', 'Halogen'),
            ('noble_gas', 'Noble Gas'),
            ('lanthanide', 'Lanthanide'),
            ('actinide', 'Actinide'),
        ]
        
        for i, (cat, name) in enumerate(categories):
            col = i % 5
            row = i // 5
            
            frame = ttk.Frame(legend_grid)
            frame.grid(row=row, column=col, padx=10, pady=2, sticky='w')
            
            color_box = tk.Label(
                frame,
                bg=ELEMENT_CATEGORIES[cat],
                width=3,
                height=1,
                relief='solid',
                borderwidth=1
            )
            color_box.pack(side='left', padx=2)
            
            text_label = tk.Label(frame, text=name, font=('Arial', 8))
            text_label.pack(side='left')
    
    def _on_element_click(self, symbol):
        """Handle element click"""
        # Deselect previous element
        if self.selected_element and self.selected_element in self.element_buttons:
            prev_btn = self.element_buttons[self.selected_element]
            prev_btn['frame'].config(relief='raised', borderwidth=1)
        
        # Select new element
        self.selected_element = symbol
        btn = self.element_buttons[symbol]
        btn['frame'].config(relief='sunken', borderwidth=3)
        
        # Update info panel
        self._update_info_panel(symbol)
        
        # Call callback if provided
        if self.on_select_callback:
            self.on_select_callback(symbol, PERIODIC_TABLE[symbol])
    
    def _on_element_hover(self, symbol, entering):
        """Handle mouse hover on element"""
        if symbol == self.selected_element:
            return
        
        btn = self.element_buttons[symbol]
        if entering:
            # Highlight on hover
            btn['frame'].config(relief='groove', borderwidth=2)
        else:
            # Reset on leave
            btn['frame'].config(relief='raised', borderwidth=1)
    
    def _update_info_panel(self, symbol):
        """Update information panel with element data"""
        if symbol not in PERIODIC_TABLE:
            return
        
        data = PERIODIC_TABLE[symbol]
        atomic_num, name, mass, electron_config, category, row, col = data
        
        # Get category name
        category_names = {
            'alkali_metal': 'Alkali Metal',
            'alkaline_earth': 'Alkaline Earth',
            'transition_metal': 'Transition Metal',
            'post_transition': 'Post-transition Metal',
            'metalloid': 'Metalloid',
            'nonmetal': 'Nonmetal',
            'halogen': 'Halogen',
            'noble_gas': 'Noble Gas',
            'lanthanide': 'Lanthanide',
            'actinide': 'Actinide',
            'unknown': 'Unknown',
        }
        
        # Update labels
        self.info_labels['symbol'].config(
            text=symbol,
            bg=ELEMENT_CATEGORIES.get(category, '#E8E8E8')
        )
        self.info_labels['name'].config(text=name)
        self.info_labels['atomic_num'].config(text=f"Atomic number: {atomic_num}")
        self.info_labels['mass'].config(
            text=f"Mass: {mass:.4f}" if isinstance(mass, float) else f"Mass: {mass}"
        )
        self.info_labels['category'].config(text=f"Category: {category_names.get(category, category)}")
        
        # Format electron configuration
        config_str = get_electron_config_string(symbol)
        total_electrons = sum(electron_config)
        self.info_labels['electron_config'].config(
            text=f"Electron config: {config_str} (Total: {total_electrons} electrons)"
        )
    
    def select_element(self, symbol):
        """Programmatically select an element"""
        if symbol in PERIODIC_TABLE:
            self._on_element_click(symbol)
    
    def run(self):
        """Run the periodic table window (standalone mode)"""
        self.window.mainloop()
    
    def show(self):
        """Show the window (when used as dialog)"""
        self.window.deiconify()
        self.window.lift()
        self.window.focus_force()
    
    def hide(self):
        """Hide the window"""
        self.window.withdraw()
    
    def destroy(self):
        """Destroy the window"""
        self.window.destroy()


class PeriodicTableDialog:
    """
    Modal dialog version of Periodic Table for element selection
    """
    
    def __init__(self, parent, current_element=None):
        self.result = None
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Chọn Nguyên Tố")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Create periodic table
        self.periodic_table = PeriodicTableWindow.__new__(PeriodicTableWindow)
        self.periodic_table.on_select_callback = self._on_select
        self.periodic_table.selected_element = None
        self.periodic_table.element_buttons = {}
        self.periodic_table.window = self.dialog
        
        # Reuse the GUI creation
        self.periodic_table.cell_width = 50
        self.periodic_table.cell_height = 50
        self.periodic_table._create_gui()
        
        # Add confirm button
        btn_frame = ttk.Frame(self.dialog)
        btn_frame.pack(fill='x', pady=10)
        
        ttk.Button(
            btn_frame, text="Select", command=self._confirm
        ).pack(side='right', padx=10)
        
        ttk.Button(
            btn_frame, text="Cancel", command=self._cancel
        ).pack(side='right')
        
        # Select current element if provided
        if current_element:
            self.periodic_table.select_element(current_element)
        
        # Center dialog
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = parent.winfo_x() + (parent.winfo_width() - width) // 2
        y = parent.winfo_y() + (parent.winfo_height() - height) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def _on_select(self, symbol, data):
        """Handle element selection"""
        self.result = symbol
    
    def _confirm(self):
        """Confirm selection"""
        if self.periodic_table.selected_element:
            self.result = self.periodic_table.selected_element
        self.dialog.destroy()
    
    def _cancel(self):
        """Cancel selection"""
        self.result = None
        self.dialog.destroy()
    
    def show(self):
        """Show dialog and return result"""
        self.dialog.wait_window()
        return self.result


# Standalone test
if __name__ == '__main__':
    def on_element_select(symbol, data):
        print(f"Selected: {symbol} - {data[1]} (Atomic #{data[0]})")
    
    pt = PeriodicTableWindow(on_select_callback=on_element_select)
    pt.run()
