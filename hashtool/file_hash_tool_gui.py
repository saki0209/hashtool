#!/usr/bin/env python3
"""
File Hashing Tool with GUI
Supports MD5, SHA-1, SHA-256, and SHA-512 algorithms
"""

import hashlib
import os
import sys
import argparse
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path
import threading

class FileHashGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("File Hashing Tool - Data Integrity")
        self.root.geometry("700x600")
        
        # Create notebook (tabs)
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_generate_tab()
        self.create_verify_tab()
        self.create_compare_tab()
        self.create_batch_tab()
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_bar = ttk.Label(root, textvariable=self.status_var, relief='sunken')
        status_bar.pack(side='bottom', fill='x')
    
    def create_generate_tab(self):
        # Generate Hash Tab
        generate_frame = ttk.Frame(self.notebook)
        self.notebook.add(generate_frame, text="Generate Hash")
        
        # File selection
        ttk.Label(generate_frame, text="Select File:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.file_path = tk.StringVar()
        ttk.Entry(generate_frame, textvariable=self.file_path, width=60).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(generate_frame, text="Browse", command=self.browse_file).grid(row=0, column=2, padx=5, pady=5)
        
        # Algorithm selection
        ttk.Label(generate_frame, text="Algorithm:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.algorithm = tk.StringVar(value="sha256")
        algorithms = [("MD5", "md5"), ("SHA-1", "sha1"), ("SHA-256", "sha256"), ("SHA-512", "sha512")]
        for i, (text, value) in enumerate(algorithms):
            ttk.Radiobutton(generate_frame, text=text, variable=self.algorithm, value=value).grid(
                row=1, column=1+i, sticky='w', padx=5, pady=5)
        
        # Generate button
        ttk.Button(generate_frame, text="Generate Hash", command=self.generate_hash).grid(
            row=2, column=0, columnspan=4, pady=10)
        
        # Hash result
        ttk.Label(generate_frame, text="Hash Result:").grid(row=3, column=0, sticky='nw', padx=5, pady=5)
        self.hash_result = scrolledtext.ScrolledText(generate_frame, width=70, height=8)
        self.hash_result.grid(row=3, column=1, columnspan=2, padx=5, pady=5, sticky='we')
        
        # Save hash button
        ttk.Button(generate_frame, text="Save Hash to File", command=self.save_hash_file).grid(
            row=4, column=1, pady=5)
    
    def create_verify_tab(self):
        # Verify Hash Tab
        verify_frame = ttk.Frame(self.notebook)
        self.notebook.add(verify_frame, text="Verify File")
        
        # File selection
        ttk.Label(verify_frame, text="Select File:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.verify_file_path = tk.StringVar()
        ttk.Entry(verify_frame, textvariable=self.verify_file_path, width=60).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(verify_frame, text="Browse", command=lambda: self.browse_file(self.verify_file_path)).grid(
            row=0, column=2, padx=5, pady=5)
        
        # Hash input
        ttk.Label(verify_frame, text="Expected Hash:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.expected_hash = tk.StringVar()
        ttk.Entry(verify_frame, textvariable=self.expected_hash, width=60).grid(row=1, column=1, padx=5, pady=5)
        
        # Or hash file selection
        ttk.Label(verify_frame, text="OR Hash File:").grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.hash_file_path = tk.StringVar()
        ttk.Entry(verify_frame, textvariable=self.hash_file_path, width=60).grid(row=2, column=1, padx=5, pady=5)
        ttk.Button(verify_frame, text="Browse", command=lambda: self.browse_file(self.hash_file_path, filetypes=[("Hash files", "*.sha256 *.md5 *.sha1 *.sha512")])).grid(
            row=2, column=2, padx=5, pady=5)
        
        # Algorithm selection
        ttk.Label(verify_frame, text="Algorithm:").grid(row=3, column=0, sticky='w', padx=5, pady=5)
        self.verify_algorithm = tk.StringVar(value="sha256")
        algo_frame = ttk.Frame(verify_frame)
        algo_frame.grid(row=3, column=1, columnspan=2, sticky='w', padx=5, pady=5)
        algorithms = [("MD5", "md5"), ("SHA-1", "sha1"), ("SHA-256", "sha256"), ("SHA-512", "sha512")]
        for i, (text, value) in enumerate(algorithms):
            ttk.Radiobutton(algo_frame, text=text, variable=self.verify_algorithm, value=value).pack(side='left', padx=5)
        
        # Verify button
        ttk.Button(verify_frame, text="Verify File", command=self.verify_file).grid(
            row=4, column=0, columnspan=3, pady=10)
        
        # Verification result
        self.verify_result = scrolledtext.ScrolledText(verify_frame, width=70, height=8)
        self.verify_result.grid(row=5, column=0, columnspan=3, padx=5, pady=5, sticky='we')
    
    def create_compare_tab(self):
        # Compare Files Tab
        compare_frame = ttk.Frame(self.notebook)
        self.notebook.add(compare_frame, text="Compare Files")
        
        # File 1 selection
        ttk.Label(compare_frame, text="File 1:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.compare_file1 = tk.StringVar()
        ttk.Entry(compare_frame, textvariable=self.compare_file1, width=50).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(compare_frame, text="Browse", command=lambda: self.browse_file(self.compare_file1)).grid(
            row=0, column=2, padx=5, pady=5)
        
        # File 2 selection
        ttk.Label(compare_frame, text="File 2:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.compare_file2 = tk.StringVar()
        ttk.Entry(compare_frame, textvariable=self.compare_file2, width=50).grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(compare_frame, text="Browse", command=lambda: self.browse_file(self.compare_file2)).grid(
            row=1, column=2, padx=5, pady=5)
        
        # Algorithm selection
        ttk.Label(compare_frame, text="Algorithm:").grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.compare_algorithm = tk.StringVar(value="sha256")
        algo_frame = ttk.Frame(compare_frame)
        algo_frame.grid(row=2, column=1, columnspan=2, sticky='w', padx=5, pady=5)
        algorithms = [("MD5", "md5"), ("SHA-1", "sha1"), ("SHA-256", "sha256"), ("SHA-512", "sha512")]
        for i, (text, value) in enumerate(algorithms):
            ttk.Radiobutton(algo_frame, text=text, variable=self.compare_algorithm, value=value).pack(side='left', padx=5)
        
        # Compare button
        ttk.Button(compare_frame, text="Compare Files", command=self.compare_files).grid(
            row=3, column=0, columnspan=3, pady=10)
        
        # Comparison result
        self.compare_result = scrolledtext.ScrolledText(compare_frame, width=70, height=10)
        self.compare_result.grid(row=4, column=0, columnspan=3, padx=5, pady=5, sticky='we')
    
    def create_batch_tab(self):
        # Batch Processing Tab
        batch_frame = ttk.Frame(self.notebook)
        self.notebook.add(batch_frame, text="Batch Process")
        
        # Folder selection
        ttk.Label(batch_frame, text="Select Folder:").grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.batch_folder = tk.StringVar()
        ttk.Entry(batch_frame, textvariable=self.batch_folder, width=50).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(batch_frame, text="Browse", command=self.browse_folder).grid(row=0, column=2, padx=5, pady=5)
        
        # File pattern
        ttk.Label(batch_frame, text="File Pattern:").grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.file_pattern = tk.StringVar(value="*.*")
        ttk.Entry(batch_frame, textvariable=self.file_pattern, width=50).grid(row=1, column=1, padx=5, pady=5)
        
        # Algorithm selection
        ttk.Label(batch_frame, text="Algorithm:").grid(row=2, column=0, sticky='w', padx=5, pady=5)
        self.batch_algorithm = tk.StringVar(value="sha256")
        algo_frame = ttk.Frame(batch_frame)
        algo_frame.grid(row=2, column=1, columnspan=2, sticky='w', padx=5, pady=5)
        algorithms = [("MD5", "md5"), ("SHA-1", "sha1"), ("SHA-256", "sha256"), ("SHA-512", "sha512")]
        for i, (text, value) in enumerate(algorithms):
            ttk.Radiobutton(algo_frame, text=text, variable=self.batch_algorithm, value=value).pack(side='left', padx=5)
        
        # Process button
        ttk.Button(batch_frame, text="Generate Hashes for All Files", command=self.batch_process).grid(
            row=3, column=0, columnspan=3, pady=10)
        
        # Batch results
        self.batch_result = scrolledtext.ScrolledText(batch_frame, width=70, height=12)
        self.batch_result.grid(row=4, column=0, columnspan=3, padx=5, pady=5, sticky='we')
        
        # Save all button
        ttk.Button(batch_frame, text="Save All Hashes to File", command=self.save_batch_hashes).grid(
            row=5, column=1, pady=5)
    
    def browse_file(self, file_var=None, filetypes=None):
        if filetypes is None:
            filetypes = [("All files", "*.*")]
        filename = filedialog.askopenfilename(filetypes=filetypes)
        if filename:
            if file_var:
                file_var.set(filename)
            else:
                self.file_path.set(filename)
    
    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.batch_folder.set(folder)
    
    def calculate_file_hash(self, file_path, algorithm='sha256', chunk_size=8192):
        """Calculate file hash (same as CLI version)"""
        try:
            hash_func = getattr(hashlib, algorithm.lower())()
        except AttributeError:
            raise ValueError(f"Unsupported algorithm: {algorithm}")
        
        try:
            with open(file_path, 'rb') as f:
                while chunk := f.read(chunk_size):
                    hash_func.update(chunk)
            return hash_func.hexdigest()
        except Exception as e:
            raise Exception(f"Error reading file: {e}")
    
    def generate_hash(self):
        file_path = self.file_path.get()
        if not file_path or not os.path.exists(file_path):
            messagebox.showerror("Error", "Please select a valid file")
            return
        
        def run_generate():
            try:
                self.status_var.set("Calculating hash...")
                algorithm = self.algorithm.get()
                hash_value = self.calculate_file_hash(file_path, algorithm)
                
                # Update GUI in main thread
                self.root.after(0, self.update_generate_result, hash_value, algorithm, file_path)
                
            except Exception as e:
                self.root.after(0, messagebox.showerror, "Error", str(e))
            finally:
                self.root.after(0, lambda: self.status_var.set("Ready"))
        
        threading.Thread(target=run_generate, daemon=True).start()
    
    def update_generate_result(self, hash_value, algorithm, file_path):
        filename = os.path.basename(file_path)
        result_text = f"File: {filename}\nAlgorithm: {algorithm.upper()}\nHash: {hash_value}\n\n"
        result_text += f"Full path: {file_path}"
        
        self.hash_result.delete(1.0, tk.END)
        self.hash_result.insert(1.0, result_text)
        
        # Store for save function
        self.last_hash = hash_value
        self.last_algorithm = algorithm
        self.last_file = file_path
    
    def save_hash_file(self):
        if not hasattr(self, 'last_hash'):
            messagebox.showwarning("Warning", "No hash to save. Please generate a hash first.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Hash files", "*.sha256 *.md5 *.sha1 *.sha512"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w') as f:
                    f.write(f"{self.last_algorithm.upper()}:{self.last_hash}  {self.last_file}\n")
                messagebox.showinfo("Success", f"Hash saved to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save hash: {e}")
    
    def verify_file(self):
        file_path = self.verify_file_path.get()
        expected_hash = self.expected_hash.get().strip()
        hash_file_path = self.hash_file_path.get()
        
        if not file_path or not os.path.exists(file_path):
            messagebox.showerror("Error", "Please select a valid file to verify")
            return
        
        if not expected_hash and not (hash_file_path and os.path.exists(hash_file_path)):
            messagebox.showerror("Error", "Please provide either an expected hash or a hash file")
            return
        
        def run_verify():
            try:
                self.status_var.set("Verifying file...")
                
                if hash_file_path and os.path.exists(hash_file_path):
                    # Parse hash file
                    with open(hash_file_path, 'r') as f:
                        line = f.readline().strip()
                    
                    if ':' in line:
                        algorithm_hash, filename = line.split('  ', 1)
                        algorithm, expected_hash = algorithm_hash.split(':', 1)
                    else:
                        algorithm = self.verify_algorithm.get()
                        expected_hash = line
                else:
                    algorithm = self.verify_algorithm.get()
                
                # Calculate actual hash
                actual_hash = self.calculate_file_hash(file_path, algorithm)
                is_valid = actual_hash.lower() == expected_hash.lower()
                
                # Update GUI in main thread
                self.root.after(0, self.update_verify_result, is_valid, actual_hash, expected_hash, algorithm)
                
            except Exception as e:
                self.root.after(0, messagebox.showerror, "Error", str(e))
            finally:
                self.root.after(0, lambda: self.status_var.set("Ready"))
        
        threading.Thread(target=run_verify, daemon=True).start()
    
    def update_verify_result(self, is_valid, actual_hash, expected_hash, algorithm):
        if is_valid:
            result_text = "✅ SUCCESS: File integrity verified!\n\n"
            result_text += f"Algorithm: {algorithm.upper()}\n"
            result_text += f"File hash: {actual_hash}\n"
        else:
            result_text = "❌ FAILED: File integrity check failed!\n\n"
            result_text += f"Algorithm: {algorithm.upper()}\n"
            result_text += f"Expected:  {expected_hash}\n"
            result_text += f"Actual:    {actual_hash}\n"
        
        self.verify_result.delete(1.0, tk.END)
        self.verify_result.insert(1.0, result_text)
    
    def compare_files(self):
        file1 = self.compare_file1.get()
        file2 = self.compare_file2.get()
        
        if not file1 or not os.path.exists(file1):
            messagebox.showerror("Error", "Please select valid File 1")
            return
        
        if not file2 or not os.path.exists(file2):
            messagebox.showerror("Error", "Please select valid File 2")
            return
        
        def run_compare():
            try:
                self.status_var.set("Comparing files...")
                algorithm = self.compare_algorithm.get()
                
                hash1 = self.calculate_file_hash(file1, algorithm)
                hash2 = self.calculate_file_hash(file2, algorithm)
                are_identical = hash1 == hash2
                
                # Update GUI in main thread
                self.root.after(0, self.update_compare_result, are_identical, hash1, hash2, algorithm, file1, file2)
                
            except Exception as e:
                self.root.after(0, messagebox.showerror, "Error", str(e))
            finally:
                self.root.after(0, lambda: self.status_var.set("Ready"))
        
        threading.Thread(target=run_compare, daemon=True).start()
    
    def update_compare_result(self, are_identical, hash1, hash2, algorithm, file1, file2):
        filename1 = os.path.basename(file1)
        filename2 = os.path.basename(file2)
        
        if are_identical:
            result_text = "✅ FILES ARE IDENTICAL\n\n"
        else:
            result_text = "❌ FILES ARE DIFFERENT\n\n"
        
        result_text += f"Algorithm: {algorithm.upper()}\n\n"
        result_text += f"File 1: {filename1}\n"
        result_text += f"Hash: {hash1}\n\n"
        result_text += f"File 2: {filename2}\n"
        result_text += f"Hash: {hash2}\n\n"
        result_text += f"Full paths:\n- {file1}\n- {file2}"
        
        self.compare_result.delete(1.0, tk.END)
        self.compare_result.insert(1.0, result_text)
    
    def batch_process(self):
        folder = self.batch_folder.get()
        pattern = self.file_pattern.get()
        
        if not folder or not os.path.exists(folder):
            messagebox.showerror("Error", "Please select a valid folder")
            return
        
        def run_batch():
            try:
                self.status_var.set("Processing files...")
                algorithm = self.batch_algorithm.get()
                
                import glob
                files = glob.glob(os.path.join(folder, pattern))
                results = []
                
                for i, file_path in enumerate(files):
                    if os.path.isfile(file_path):
                        self.root.after(0, lambda: self.status_var.set(f"Processing {i+1}/{len(files)}: {os.path.basename(file_path)}"))
                        hash_value = self.calculate_file_hash(file_path, algorithm)
                        results.append((os.path.basename(file_path), hash_value, file_path))
                
                # Update GUI in main thread
                self.root.after(0, self.update_batch_result, results, algorithm)
                self.batch_results_data = results
                self.batch_algorithm_used = algorithm
                
            except Exception as e:
                self.root.after(0, messagebox.showerror, "Error", str(e))
            finally:
                self.root.after(0, lambda: self.status_var.set("Ready"))
        
        threading.Thread(target=run_batch, daemon=True).start()
    
    def update_batch_result(self, results, algorithm):
        result_text = f"Batch Hash Results - {algorithm.upper()}\n"
        result_text += "=" * 50 + "\n\n"
        
        for filename, hash_value, full_path in results:
            result_text += f"File: {filename}\n"
            result_text += f"Hash: {hash_value}\n"
            result_text += f"Path: {full_path}\n"
            result_text += "-" * 40 + "\n"
        
        result_text += f"\nTotal files processed: {len(results)}"
        
        self.batch_result.delete(1.0, tk.END)
        self.batch_result.insert(1.0, result_text)
    
    def save_batch_hashes(self):
        if not hasattr(self, 'batch_results_data'):
            messagebox.showwarning("Warning", "No batch results to save. Please process files first.")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w') as f:
                    for file_name, hash_value, full_path in self.batch_results_data:
                        f.write(f"{self.batch_algorithm_used.upper()}:{hash_value}  {full_path}\n")
                messagebox.showinfo("Success", f"All hashes saved to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save hashes: {e}")

# Keep the original CLI functionality
def main():
    # If no arguments provided, launch GUI
    if len(sys.argv) == 1:
        root = tk.Tk()
        app = FileHashGUI(root)
        root.mainloop()
    else:
        # Use the original CLI functionality
        # ... (include the original CLI code here)
        pass

if __name__ == '__main__':
    main()