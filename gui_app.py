import tkinter as tk
from tkinter import filedialog, messagebox
from crypto_utils import encrypt_message, decrypt_message
from stego_utils import hide_data, extract_data

def browse_image(entry_widget):
    path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")])
    if path:
        entry_widget.delete(0, tk.END)
        entry_widget.insert(0, path)

def do_hide():
    image_path = image_entry.get()
    message = message_text.get("1.0", tk.END).strip()
    password = password_entry.get()

    if not image_path or not message or not password:
        messagebox.showerror("Error", "Please fill in image, message, and password.")
        return

    try:
        encrypted = encrypt_message(message, password)
        output_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[("PNG image", "*.png")],
            title="Save stego image as..."
        )
        if not output_path:
            return
        hide_data(image_path, encrypted, output_path)
        messagebox.showinfo("Success", f"Message hidden successfully!\nSaved to:\n{output_path}")
    except Exception as e:
        messagebox.showerror("Error", str(e))

def do_extract():
    image_path = image_entry.get()
    password = password_entry.get()

    if not image_path or not password:
        messagebox.showerror("Error", "Please provide the stego image and password.")
        return

    try:
        extracted_bytes = extract_data(image_path)
        decrypted = decrypt_message(extracted_bytes, password)
        result_text.delete("1.0", tk.END)
        result_text.insert(tk.END, decrypted)
        messagebox.showinfo("Success", "Message extracted and decrypted successfully!")
    except Exception as e:
        messagebox.showerror("Error", "Failed to extract/decrypt. Wrong password or no hidden data?\n\n" + str(e))

# ---- Build the window ----
root = tk.Tk()
root.title("Secure Image Steganography (AES + LSB)")
root.geometry("500x550")

tk.Label(root, text="Image file (cover or stego image):").pack(pady=(10, 0))
image_frame = tk.Frame(root)
image_frame.pack(pady=5)
image_entry = tk.Entry(image_frame, width=45)
image_entry.pack(side=tk.LEFT, padx=5)
tk.Button(image_frame, text="Browse", command=lambda: browse_image(image_entry)).pack(side=tk.LEFT)

tk.Label(root, text="Secret message (for hiding):").pack(pady=(10, 0))
message_text = tk.Text(root, height=5, width=50)
message_text.pack(pady=5)

tk.Label(root, text="Password:").pack(pady=(10, 0))
password_entry = tk.Entry(root, width=45, show="*")
password_entry.pack(pady=5)

btn_frame = tk.Frame(root)
btn_frame.pack(pady=15)
tk.Button(btn_frame, text="Hide Message in Image", command=do_hide, width=22, bg="#4CAF50", fg="white").pack(side=tk.LEFT, padx=5)
tk.Button(btn_frame, text="Extract Message from Image", command=do_extract, width=25, bg="#2196F3", fg="white").pack(side=tk.LEFT, padx=5)

tk.Label(root, text="Extracted message (after decrypting):").pack(pady=(10, 0))
result_text = tk.Text(root, height=5, width=50)
result_text.pack(pady=5)

root.mainloop()