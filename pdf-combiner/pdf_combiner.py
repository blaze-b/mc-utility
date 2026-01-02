#!/usr/bin/env python3
"""
PDF Combiner - Combine multiple PDF files into one

This script provides both command-line and GUI interfaces to combine
multiple PDF files into a single PDF document.
"""

import os
import sys
from pathlib import Path

try:
    from pypdf import PdfWriter, PdfReader
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False

try:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk, scrolledtext
    TKINTER_AVAILABLE = True
except ImportError:
    TKINTER_AVAILABLE = False


def combine_pdfs(input_files, output_file):
    """
    Combine multiple PDF files into one.
    
    Args:
        input_files (list): List of input PDF file paths
        output_file (str): Output PDF file path
    
    Returns:
        tuple: (success: bool, message: str)
    """
    if not PYPDF_AVAILABLE:
        return False, "pypdf is not installed. Please install it: pip install pypdf"
    
    if not input_files:
        return False, "No input files provided"
    
    # Check if all input files exist
    missing_files = [f for f in input_files if not os.path.exists(f)]
    if missing_files:
        return False, f"Files not found: {', '.join(missing_files)}"
    
    try:
        writer = PdfWriter()
        total_pages = 0
        
        # Add pages from each PDF
        for pdf_file in input_files:
            try:
                reader = PdfReader(pdf_file)
                num_pages = len(reader.pages)
                
                for page in reader.pages:
                    writer.add_page(page)
                
                total_pages += num_pages
                print(f"  Added {num_pages} pages from {os.path.basename(pdf_file)}")
                
            except Exception as e:
                return False, f"Error reading {os.path.basename(pdf_file)}: {str(e)}"
        
        # Write the combined PDF
        with open(output_file, 'wb') as output:
            writer.write(output)
        
        output_size = os.path.getsize(output_file) / (1024 * 1024)  # Size in MB
        
        return True, f"Successfully combined {len(input_files)} PDF(s) into {output_file}\n" \
                    f"Total pages: {total_pages}\n" \
                    f"Output size: {output_size:.2f} MB"
        
    except Exception as e:
        return False, f"Error combining PDFs: {str(e)}"


def combine_pdfs_cli(input_files, output_file):
    """Command-line interface for combining PDFs."""
    print(f"Combining {len(input_files)} PDF file(s)...")
    success, message = combine_pdfs(input_files, output_file)
    
    if success:
        print(f"✓ {message}")
        return 0
    else:
        print(f"✗ {message}")
        return 1


class PDFCombinerGUI:
    """GUI application for combining PDF files."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Combiner")
        self.root.geometry("700x600")
        self.root.resizable(True, True)
        
        self.pdf_files = []
        
        self.setup_ui()
        
    def setup_ui(self):
        """Set up the user interface."""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="PDF Combiner", 
                                font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Add PDFs button
        add_btn = ttk.Button(main_frame, text="Add PDF Files", 
                            command=self.add_pdfs)
        add_btn.grid(row=1, column=0, padx=5, pady=5, sticky=tk.W)
        
        # Remove selected button
        remove_btn = ttk.Button(main_frame, text="Remove Selected", 
                               command=self.remove_selected)
        remove_btn.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        
        # Clear all button
        clear_btn = ttk.Button(main_frame, text="Clear All", 
                              command=self.clear_all)
        clear_btn.grid(row=1, column=2, padx=5, pady=5, sticky=tk.W)
        
        # Listbox with scrollbar for PDF files
        list_frame = ttk.Frame(main_frame)
        list_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, 
                                 selectmode=tk.EXTENDED, height=15)
        self.listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.listbox.yview)
        
        # Move up/down buttons
        move_frame = ttk.Frame(main_frame)
        move_frame.grid(row=3, column=0, columnspan=3, pady=5)
        
        move_up_btn = ttk.Button(move_frame, text="↑ Move Up", 
                                command=self.move_up)
        move_up_btn.pack(side=tk.LEFT, padx=5)
        
        move_down_btn = ttk.Button(move_frame, text="↓ Move Down", 
                                  command=self.move_down)
        move_down_btn.pack(side=tk.LEFT, padx=5)
        
        # Output file selection
        output_frame = ttk.Frame(main_frame)
        output_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=10)
        output_frame.columnconfigure(1, weight=1)
        
        ttk.Label(output_frame, text="Output File:").grid(row=0, column=0, sticky=tk.W, padx=5)
        
        self.output_var = tk.StringVar()
        output_entry = ttk.Entry(output_frame, textvariable=self.output_var, width=50)
        output_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        
        browse_btn = ttk.Button(output_frame, text="Browse...", 
                               command=self.browse_output)
        browse_btn.grid(row=0, column=2, padx=5)
        
        # Combine button
        combine_btn = ttk.Button(main_frame, text="Combine PDFs", 
                               command=self.combine_pdfs, style="Accent.TButton")
        combine_btn.grid(row=5, column=0, columnspan=3, pady=20)
        
        # Status text area
        status_label = ttk.Label(main_frame, text="Status:")
        status_label.grid(row=6, column=0, columnspan=3, sticky=tk.W, pady=(10, 5))
        
        self.status_text = scrolledtext.ScrolledText(main_frame, height=6, 
                                                     wrap=tk.WORD, state=tk.DISABLED)
        self.status_text.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # Initial status
        self.update_status("Ready. Click 'Add PDF Files' to start.")
        
    def add_pdfs(self):
        """Open file dialog to add PDF files."""
        files = filedialog.askopenfilenames(
            title="Select PDF Files",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        
        if files:
            for file in files:
                if file not in self.pdf_files:
                    self.pdf_files.append(file)
                    self.listbox.insert(tk.END, os.path.basename(file))
            
            self.update_status(f"Added {len(files)} file(s). Total: {len(self.pdf_files)} file(s)")
    
    def remove_selected(self):
        """Remove selected PDF files from the list."""
        selected_indices = self.listbox.curselection()
        
        if not selected_indices:
            messagebox.showwarning("No Selection", "Please select files to remove.")
            return
        
        # Remove in reverse order to maintain indices
        for index in reversed(selected_indices):
            self.listbox.delete(index)
            del self.pdf_files[index]
        
        self.update_status(f"Removed {len(selected_indices)} file(s). Remaining: {len(self.pdf_files)} file(s)")
    
    def clear_all(self):
        """Clear all PDF files from the list."""
        if self.pdf_files:
            if messagebox.askyesno("Clear All", "Are you sure you want to clear all files?"):
                self.pdf_files.clear()
                self.listbox.delete(0, tk.END)
                self.update_status("All files cleared.")
    
    def move_up(self):
        """Move selected item up in the list."""
        selected = self.listbox.curselection()
        if not selected or selected[0] == 0:
            return
        
        index = selected[0]
        # Swap with item above
        self.pdf_files[index], self.pdf_files[index - 1] = \
            self.pdf_files[index - 1], self.pdf_files[index]
        
        # Update listbox
        item = self.listbox.get(index)
        self.listbox.delete(index)
        self.listbox.insert(index - 1, item)
        self.listbox.selection_clear(0, tk.END)
        self.listbox.selection_set(index - 1)
    
    def move_down(self):
        """Move selected item down in the list."""
        selected = self.listbox.curselection()
        if not selected or selected[0] == len(self.pdf_files) - 1:
            return
        
        index = selected[0]
        # Swap with item below
        self.pdf_files[index], self.pdf_files[index + 1] = \
            self.pdf_files[index + 1], self.pdf_files[index]
        
        # Update listbox
        item = self.listbox.get(index)
        self.listbox.delete(index)
        self.listbox.insert(index + 1, item)
        self.listbox.selection_clear(0, tk.END)
        self.listbox.selection_set(index + 1)
    
    def browse_output(self):
        """Open file dialog to select output file."""
        file = filedialog.asksaveasfilename(
            title="Save Combined PDF As",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        
        if file:
            self.output_var.set(file)
    
    def combine_pdfs(self):
        """Combine the PDF files."""
        if not self.pdf_files:
            messagebox.showerror("No Files", "Please add at least one PDF file.")
            return
        
        output_file = self.output_var.get().strip()
        if not output_file:
            messagebox.showerror("No Output File", "Please specify an output file.")
            return
        
        # Check if output file already exists
        if os.path.exists(output_file):
            if not messagebox.askyesno("File Exists", 
                                     f"File '{os.path.basename(output_file)}' already exists.\n"
                                     "Do you want to overwrite it?"):
                return
        
        # Disable combine button during processing
        self.update_status("Combining PDFs... Please wait.")
        self.root.update()
        
        try:
            success, message = combine_pdfs(self.pdf_files, output_file)
            
            if success:
                self.update_status(message)
                messagebox.showinfo("Success", f"PDFs combined successfully!\n\n{message}")
                
                # Ask if user wants to open the file
                if messagebox.askyesno("Open File", "Do you want to open the combined PDF?"):
                    self.open_pdf(output_file)
            else:
                self.update_status(f"Error: {message}")
                messagebox.showerror("Error", message)
                
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            self.update_status(f"Error: {error_msg}")
            messagebox.showerror("Error", error_msg)
    
    def open_pdf(self, file_path):
        """Open PDF file with default system viewer."""
        import platform
        import subprocess
        
        try:
            if platform.system() == 'Darwin':  # macOS
                subprocess.run(['open', file_path])
            elif platform.system() == 'Windows':
                os.startfile(file_path)
            else:  # Linux
                subprocess.run(['xdg-open', file_path])
        except Exception as e:
            messagebox.showwarning("Open Failed", 
                                 f"Could not open PDF automatically.\n"
                                 f"Please open manually: {file_path}\n\n"
                                 f"Error: {str(e)}")
    
    def update_status(self, message):
        """Update the status text area."""
        self.status_text.config(state=tk.NORMAL)
        self.status_text.delete(1.0, tk.END)
        self.status_text.insert(1.0, message)
        self.status_text.config(state=tk.DISABLED)


def main():
    """Main function to handle command line arguments or launch GUI."""
    if len(sys.argv) > 1:
        # Command-line mode
        if sys.argv[1] in ['-h', '--help', 'help']:
            print("PDF Combiner - Combine multiple PDF files into one")
            print("\nUsage:")
            print("  GUI Mode:  python pdf_combiner.py")
            print("  CLI Mode:  python pdf_combiner.py <output.pdf> <input1.pdf> [input2.pdf] ...")
            print("\nExamples:")
            print("  python pdf_combiner.py                    # Launch GUI")
            print("  python pdf_combiner.py combined.pdf file1.pdf file2.pdf")
            print("\nNote: Requires pypdf library")
            print("  Install with: pip install pypdf")
            sys.exit(0)
        
        if len(sys.argv) < 3:
            print("Error: CLI mode requires at least output file and one input file")
            print("Usage: python pdf_combiner.py <output.pdf> <input1.pdf> [input2.pdf] ...")
            print("Or run without arguments to launch GUI: python pdf_combiner.py")
            sys.exit(1)
        
        output_file = sys.argv[1]
        input_files = sys.argv[2:]
        
        exit_code = combine_pdfs_cli(input_files, output_file)
        sys.exit(exit_code)
    
    else:
        # GUI mode
        if not TKINTER_AVAILABLE:
            print("Error: tkinter is not available.")
            print("\nSolutions:")
            print("1. Use system Python (which includes tkinter):")
            print("   /usr/bin/python3 pdf-combiner/pdf_combiner.py")
            print("\n2. Install tkinter for Homebrew Python (macOS):")
            print("   brew install python-tk")
            print("\n3. Use CLI mode instead:")
            print("   python pdf-combiner/pdf_combiner.py output.pdf file1.pdf file2.pdf")
            print("\n4. On Linux, install with: sudo apt-get install python3-tk")
            sys.exit(1)
        
        if not PYPDF_AVAILABLE:
            try:
                root = tk.Tk()
                root.withdraw()  # Hide main window
                messagebox.showerror("Missing Dependency", 
                                  "pypdf is not installed.\n\n"
                                  "Please install it:\n"
                                  "pip install pypdf")
            except:
                print("Error: pypdf is not installed.")
                print("Please install it: pip install pypdf")
            sys.exit(1)
        
        root = tk.Tk()
        app = PDFCombinerGUI(root)
        root.mainloop()


if __name__ == "__main__":
    main()

