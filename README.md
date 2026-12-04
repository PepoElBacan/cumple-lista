# Lista del Cumple

App en Streamlit + Supabase para que los invitados se anoten con lo que llevan al cumpleaños.
Los invitados no necesitan cuenta: solo abren el enlace, escriben su nombre y se anotan.

- **Invitados:** la URL de la app.
- **Organización:** la misma URL terminando en `?admin=1`. Pide la contraseña `ADMIN_PASSWORD`.
  No hay ningún enlace a esa vista desde la página principal.

## 1. Crear la base de datos (Supabase)

1. Crea un proyecto en https://supabase.com (el plan gratis alcanza).
2. Abre **SQL Editor > New query**, pega todo `supabase_schema.sql` y pulsa **Run**.
   Eso crea las tablas y carga la lista de comida para 70 personas (180 completos y lo que va con ellos).
3. En **Project Settings > API** copia la `Project URL` y la clave `service_role`.

La app guarda la clave `service_role` solo en el servidor de Streamlit, nunca en el navegador.
Las tablas tienen RLS activado sin políticas, así que la clave `anon` pública no puede leer ni escribir nada.

## 2. Probarla en tu computador

```bash
cd cumple-app
pip install -r requirements.txt
```

Copia `.streamlit/secrets.toml.example` como `.streamlit/secrets.toml` y rellénalo. Luego:

```bash
streamlit run app.py
```

Para probar la interfaz sin Supabase (datos falsos en memoria, se pierden al cerrar):

```bash
CUMPLE_DEMO=1 streamlit run app.py
```

En PowerShell: `$env:CUMPLE_DEMO=1; streamlit run app.py`. El panel de organización en modo demo
también pide `ADMIN_PASSWORD`, así que igual necesitas `secrets.toml` con esa línea.

## 3. Publicarla (Streamlit Community Cloud)

1. Sube esta carpeta a un repositorio de GitHub. `secrets.toml` está en `.gitignore`: no lo subas.
2. En https://share.streamlit.io elige **New app**, apunta al repositorio y a `app.py`.
3. En **Advanced settings > Secrets** pega el contenido de tu `secrets.toml`.
4. Deploy. Esa URL es la que le mandas a tus amigos.

## Cambiar cantidades o la lista

Desde el panel (`?admin=1`) puedes agregar, editar y borrar cosas, quitar aportes y cambiar
título, fecha y lugar. Las cantidades iniciales suponen unos 2,5 completos por persona.

## Archivos

- `app.py`: toda la app (vista de invitados y panel).
- `supabase_schema.sql`: tablas, seguridad y lista inicial.
- `demo_db.py`: base falsa en memoria, solo para pruebas.
