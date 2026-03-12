import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector

# ====================================
# CONEXIÓN A LA BASE DE DATOS
# ====================================
conexion = mysql.connector.connect(
    host="10.0.1.17",
    user="prueba",
    password="root",
    database="GestionEquipos"
)
cursor = conexion.cursor()

# ====================================
# FUNCIONES PRINCIPALES
# ====================================

def mostrar_datos():
    """Muestra todos los registros de la tabla Equipos."""
    for fila in tree.get_children():
        tree.delete(fila)
    
    cursor.execute("SELECT * FROM Equipos")
    for row in cursor.fetchall():
        # No mostramos el ID en la tabla, pero lo guardamos oculto en el 'tags'
        tree.insert("", "end", values=row[1:], tags=(row[0],))  


def buscar_datos():
    """Busca registros según texto ingresado."""
    busqueda = buscar_entry.get()
    for fila in tree.get_children():
        tree.delete(fila)

    sql = """
        SELECT * FROM Equipos 
        WHERE TipoEquipo LIKE %s OR Marca LIKE %s OR Modelo LIKE %s 
        OR Serie LIKE %s OR Estado LIKE %s
    """
    valor = ("%" + busqueda + "%",) * 5
    cursor.execute(sql, valor)

    for row in cursor.fetchall():
        tree.insert("", "end", values=row[1:], tags=(row[0],))  


def agregar_equipo():
    """Agrega un nuevo registro."""
    tipo = tipo_entry.get()
    marca = marca_entry.get()
    modelo = modelo_entry.get()
    serie = serie_entry.get()
    estado = estado_combo.get()
    ubicacion = ubicacion_entry.get()

    if not tipo or not marca or not modelo:
        messagebox.showwarning("Advertencia", "Completa todos los campos obligatorios.")
        return

    sql = """
        INSERT INTO Equipos (TipoEquipo, Marca, Modelo, Serie, Estado, IdUbicacion)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    cursor.execute(sql, (tipo, marca, modelo, serie, estado, ubicacion))
    conexion.commit()
    mostrar_datos()
    limpiar_campos()
    messagebox.showinfo("Éxito", "Equipo agregado correctamente.")


def eliminar_equipo():
    """Elimina el registro seleccionado."""
    seleccionado = tree.selection()
    if not seleccionado:
        messagebox.showwarning("Advertencia", "Selecciona un registro para eliminar.")
        return

    item = tree.item(seleccionado)
    id_equipo = tree.item(seleccionado, 'tags')[0]  # Recupera el ID oculto

    cursor.execute("DELETE FROM Equipos WHERE IdEquipo = %s", (id_equipo,))
    conexion.commit()
    mostrar_datos()
    messagebox.showinfo("Eliminado", "Registro eliminado correctamente.")


def editar_equipo():
    """Edita el registro seleccionado."""
    seleccionado = tree.selection()
    if not seleccionado:
        messagebox.showwarning("Advertencia", "Selecciona un registro para editar.")
        return

    id_equipo = tree.item(seleccionado, 'tags')[0]  # ID oculto

    tipo = tipo_entry.get()
    marca = marca_entry.get()
    modelo = modelo_entry.get()
    serie = serie_entry.get()
    estado = estado_combo.get()
    ubicacion = ubicacion_entry.get()

    sql = """
        UPDATE Equipos 
        SET TipoEquipo=%s, Marca=%s, Modelo=%s, Serie=%s, Estado=%s, IdUbicacion=%s
        WHERE IdEquipo=%s
    """
    cursor.execute(sql, (tipo, marca, modelo, serie, estado, ubicacion, id_equipo))
    conexion.commit()
    mostrar_datos()
    limpiar_campos()
    messagebox.showinfo("Actualizado", "Registro editado correctamente.")


def seleccionar_fila(event):
    """Llena los campos al seleccionar una fila."""
    seleccionado = tree.selection()
    if seleccionado:
        valores = tree.item(seleccionado, 'values')
        tipo_entry.delete(0, tk.END)
        marca_entry.delete(0, tk.END)
        modelo_entry.delete(0, tk.END)
        serie_entry.delete(0, tk.END)
        ubicacion_entry.delete(0, tk.END)

        tipo_entry.insert(0, valores[0])
        marca_entry.insert(0, valores[1])
        modelo_entry.insert(0, valores[2])
        serie_entry.insert(0, valores[3])
        estado_combo.set(valores[4])
        ubicacion_entry.insert(0, valores[5])


def limpiar_campos():
    """Limpia los campos y vuelve a mostrar los datos."""
    tipo_entry.delete(0, tk.END)
    marca_entry.delete(0, tk.END)
    modelo_entry.delete(0, tk.END)
    serie_entry.delete(0, tk.END)
    estado_combo.set("")
    ubicacion_entry.delete(0, tk.END)
    buscar_entry.delete(0, tk.END)
    mostrar_datos()


def salir():
    ventana.destroy()


# ====================================
# INTERFAZ GRÁFICA
# ====================================

ventana = tk.Tk()
ventana.title("Gestión de Equipos")
ventana.geometry("900x550")
ventana.config(bg="#708090")

# --- Sección de búsqueda ---
tk.Label(ventana, text="Buscar equipo:", bg="#e8f5e9", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=5, pady=5)
buscar_entry = tk.Entry(ventana, width=30)
buscar_entry.grid(row=0, column=1, padx=5)
tk.Button(ventana, text="Buscar", command=buscar_datos, bg="#81c784").grid(row=0, column=2, padx=5)
tk.Button(ventana, text="Mostrar todos", command=mostrar_datos, bg="#aed581").grid(row=0, column=3, padx=5)

# --- Campos de entrada ---
labels = ["Tipo", "Marca", "Modelo", "Serie", "Estado", "IdUbicacion"]
entries = []

for i, label in enumerate(labels):
    tk.Label(ventana, text=label + ":", bg="#e8f5e9").grid(row=i+1, column=0, padx=5, pady=2, sticky="e")
    if label == "Estado":
        entry = ttk.Combobox(ventana, values=["Activo", "Inactivo", "Reparación", "Baja", "Obsolescencia"], state="readonly", width=22)
    else:
        entry = tk.Entry(ventana, width=25)
    entry.grid(row=i+1, column=1, pady=2)
    entries.append(entry)

tipo_entry, marca_entry, modelo_entry, serie_entry, estado_combo, ubicacion_entry = entries

# --- Botones de acción ---
tk.Button(ventana, text="Agregar", command=agregar_equipo, bg="#a5d6a7").grid(row=1, column=2, padx=10)
tk.Button(ventana, text="Editar", command=editar_equipo, bg="#64b5f6").grid(row=2, column=2, padx=10)
tk.Button(ventana, text="Eliminar", command=eliminar_equipo, bg="#ef9a9a").grid(row=3, column=2, padx=10)
tk.Button(ventana, text="Limpiar", command=limpiar_campos, bg="#e0e0e0").grid(row=4, column=2, padx=10)
tk.Button(ventana, text="Salir", command=salir, bg="#e57373", fg="black").grid(row=5, column=2, padx=10, pady=10)

# --- Tabla de resultados (sin mostrar idEquipo) ---
cols = ("TipoEquipo", "Marca", "Modelo", "Serie", "Estado", "IdUbicacion")
tree = ttk.Treeview(ventana, columns=cols, show="headings", height=12)

for col in cols:
    tree.heading(col, text=col)
    tree.column(col, width=120)

tree.grid(row=8, column=0, columnspan=4, padx=10, pady=10)
tree.bind("<ButtonRelease-1>", seleccionar_fila)

# --- Mostrar registros al iniciar ---
mostrar_datos()

ventana.mainloop()
