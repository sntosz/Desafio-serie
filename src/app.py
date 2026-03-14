import streamlit as st
import folium
from folium.plugins import Draw
from streamlit_folium import st_folium
import json
import uuid
import pandas as pd

st.set_page_config(page_title="Sanesul - Geoprocessamento", layout="wide")

st.title("🗺️ Geoprocessamento - Sanesul")
st.markdown("""
Esta aplicação permite a visualização e manipulação de dados geoespaciais em um mapa interativo.
Você pode carregar arquivos **GeoJSON**, desenhar novos elementos (pontos, linhas, polígonos), editar propriedades e exportar os dados.
""")

if 'geojson_data' not in st.session_state:
    st.session_state.geojson_data = {"type": "FeatureCollection", "features": []}

# Maintain map center and zoom state
if 'map_center' not in st.session_state:
    st.session_state.map_center = [-20.4697, -54.6201]
if 'map_zoom' not in st.session_state:
    st.session_state.map_zoom = 12

# Unidades Sanesul Campo Grande/MS
sanesul_units = [
    {
        "id": "sanesul_sede",
        "type": "Feature",
        "properties": {
            "name": "Sanesul - Sede Administrativa",
            "description": "Sede Administrativa da Empresa de Saneamento de Mato Grosso do Sul",
            "address": "Rua Dr. Zerbini, 421 - Chácara Cachoeira, Campo Grande - MS",
            "is_sanesul": True
        },
        "geometry": {
            "type": "Point",
            "coordinates": [-54.5833441, -20.4552435]
        }
    },
    {
        "id": "sanesul_lab",
        "type": "Feature",
        "properties": {
            "name": "Sanesul - Laboratório Central",
            "description": "Laboratório de Controle de Qualidade",
            "address": "Rua Estrela do Sul, 300 - Vilas Boas, Campo Grande - MS",
            "is_sanesul": True
        },
        "geometry": {
            "type": "Point",
            "coordinates": [-54.5966345, -20.4851252]
        }
    }
]

# Ensure Sanesul units are always loaded
sanesul_ids = [u['id'] for u in sanesul_units]
existing_sanesul_ids = [f['id'] for f in st.session_state.geojson_data['features'] if f.get('id') in sanesul_ids]

for unit in sanesul_units:
    if unit['id'] not in existing_sanesul_ids:
        st.session_state.geojson_data['features'].append(unit)


# --- SIDEBAR ---
with st.sidebar:
    st.header("📂 Importação de Dados")
    uploaded_file = st.file_uploader("Selecione um arquivo GeoJSON", type=["json", "geojson"])

    if uploaded_file is not None:
        try:
            bytes_data = uploaded_file.getvalue()
            data = json.loads(bytes_data)
            if 'type' in data and data['type'] == 'FeatureCollection':
                # Generate missing IDs and normalize properties
                for f in data.get('features', []):
                    if 'id' not in f:
                        f['id'] = str(uuid.uuid4())
                    if 'properties' not in f:
                        f['properties'] = {"name": "Elemento Importado"}

                # Merge existing data
                current_ids = {f['id'] for f in st.session_state.geojson_data['features']}
                new_features = [f for f in data.get('features', []) if f['id'] not in current_ids]
                st.session_state.geojson_data['features'].extend(new_features)

                st.success(f"{len(new_features)} elementos importados com sucesso!")
            else:
                st.error("O arquivo não é um FeatureCollection GeoJSON válido.")
        except json.JSONDecodeError:
            st.error("Erro ao ler o arquivo JSON.")

    st.markdown("---")
    st.header("💾 Exportação de Dados")
    st.download_button(
        label="Baixar Dados Atuais (GeoJSON)",
        data=json.dumps(st.session_state.geojson_data, indent=2),
        file_name="mapa_sanesul.geojson",
        mime="application/json",
        use_container_width=True
    )
    st.markdown("---")
    if st.button("🗑️ Limpar Mapa", use_container_width=True):
        # Keep only Sanesul
        st.session_state.geojson_data['features'] = [f for f in st.session_state.geojson_data['features'] if f.get('id') in sanesul_ids]
        st.rerun()

# --- MAIN CONTENT ---
col_map, col_panel = st.columns([3, 1])

# State tracking for drawing
if 'last_seen_drawing' not in st.session_state:
    st.session_state.last_seen_drawing = None

# Temporary state to trigger rerun after adding new element
should_rerun = False

with col_map:
    # Initialize Map
    m = folium.Map(location=st.session_state.map_center, zoom_start=st.session_state.map_zoom)

    # Feature groups for organization
    fg_sanesul = folium.FeatureGroup(name="Unidades Sanesul").add_to(m)
    fg_others = folium.FeatureGroup(name="Outros Elementos").add_to(m)

    for feature in st.session_state.geojson_data.get('features', []):
        geom_type = feature.get('geometry', {}).get('type', '')
        props = feature.get('properties', {})
        is_sanesul = props.get('is_sanesul', False)

        # Build Popup
        popup_html = f"<div style='min-width: 200px;'><h4>{props.get('name', 'Sem Nome')}</h4><hr>"

        if is_sanesul:
            popup_html += f"<b>Endereço:</b> {props.get('address', '')}<br>"

            coords = feature['geometry']['coordinates']
            popup_html += f"<b>Coordenadas:</b><br>Lat: {coords[1]:.6f}<br>Lon: {coords[0]:.6f}<br>"

        for k, v in props.items():
            if k not in ['name', 'is_sanesul', 'address']:
                popup_html += f"<b>{k.capitalize()}:</b> {v}<br>"

        popup_html += "</div>"

        # Add to Map
        if geom_type == 'Point':
            coords = feature['geometry']['coordinates']
            lat_lon = [coords[1], coords[0]]

            if is_sanesul:
                folium.Marker(
                    location=lat_lon,
                    popup=folium.Popup(popup_html, max_width=300),
                    tooltip=props.get('name'),
                    icon=folium.Icon(color='darkblue', icon='tint', prefix='fa')
                ).add_to(fg_sanesul)
            else:
                folium.Marker(
                    location=lat_lon,
                    popup=folium.Popup(popup_html, max_width=300),
                    tooltip=props.get('name', 'Ponto'),
                    icon=folium.Icon(color='orange', icon='info-sign')
                ).add_to(fg_others)
        else:
            folium.GeoJson(
                feature,
                name=props.get('name', f"Elemento {geom_type}"),
                tooltip=props.get('name', f"{geom_type}"),
                popup=folium.Popup(popup_html, max_width=300),
                style_function=lambda x: {'fillColor': '#ffaf00', 'color': 'orange', 'weight': 3}
            ).add_to(fg_others)

    # Add Draw Plugin for new elements
    draw = Draw(
        export=False,
        position='topleft',
        draw_options={'polyline': True, 'polygon': True, 'circle': False, 'rectangle': True, 'marker': True, 'circlemarker': False},
        edit_options={'edit': False, 'remove': False} # Editing handled via side panel
    )
    draw.add_to(m)

    # Layer Control
    folium.LayerControl().add_to(m)

    # Render Map
    st_data = st_folium(m, width="100%", height=550, returned_objects=["last_active_drawing", "center", "zoom"])

with col_panel:
    st.write("### ✏️ Editar Elementos")

    if st_data:
        # Update map view state
        if st_data.get("center"):
            st.session_state.map_center = [st_data["center"]["lat"], st_data["center"]["lng"]]
        if st_data.get("zoom"):
            st.session_state.map_zoom = st_data["zoom"]

        # Process newly drawn elements
        if st_data.get("last_active_drawing"):
            new_feature = st_data["last_active_drawing"]

            # Check if the feature is newly drawn
            if st.session_state.last_seen_drawing != new_feature['geometry']:
                st.session_state.last_seen_drawing = new_feature['geometry']

                feature_copy = dict(new_feature)
                feature_copy['id'] = str(uuid.uuid4())
                feature_copy['properties'] = {'name': f'Novo {feature_copy["geometry"]["type"]}', 'description': ''}

                st.session_state.geojson_data['features'].append(feature_copy)
                should_rerun = True

    # Selector for editing existing features
    features_list = st.session_state.geojson_data.get('features', [])
    feature_options = {f['id']: f['properties'].get('name', f['id']) for f in features_list}

    if feature_options:
        selected_id = st.selectbox("Selecione o elemento", options=list(feature_options.keys()), format_func=lambda x: feature_options[x])
        selected_feature = next((f for f in features_list if f['id'] == selected_id), None)

        if selected_feature:
            is_sanesul = selected_feature['properties'].get('is_sanesul', False)
            geom_type = selected_feature['geometry']['type']

            st.caption(f"Tipo: {geom_type} | ID: {selected_id[:8]}...")

            with st.form("edit_form"):
                new_name = st.text_input("Nome", value=selected_feature['properties'].get('name', ''))
                new_desc = st.text_area("Descrição", value=selected_feature['properties'].get('description', ''))

                if is_sanesul:
                    new_addr = st.text_input("Endereço", value=selected_feature['properties'].get('address', ''))

                submitted = st.form_submit_button("Salvar Alterações", type="primary")

                if submitted:
                    selected_feature['properties']['name'] = new_name
                    selected_feature['properties']['description'] = new_desc
                    if is_sanesul:
                        selected_feature['properties']['address'] = new_addr
                    st.success("Salvo!")
                    should_rerun = True

            if not is_sanesul:
                if st.button("🗑️ Excluir Elemento", use_container_width=True):
                    st.session_state.geojson_data['features'] = [f for f in features_list if f['id'] != selected_id]
                    st.session_state.last_seen_drawing = None
                    should_rerun = True
            else:
                st.info("📌 Unidade fixa da Sanesul. Não pode ser removida.")
    else:
        st.info("Nenhum elemento disponível. Desenhe no mapa ou importe um arquivo.")

# Force rerun if state changed
if should_rerun:
    st.rerun()

st.markdown("---")

# --- DATA TABLE ---
st.write("### 📊 Tabela de Dados")
if features_list:
    df_data = []
    for f in features_list:
        props = f.get('properties', {})
        geom_type = f.get('geometry', {}).get('type', 'Unknown')

        row = {
            "ID": f.get('id', '')[:8],
            "Tipo Geometria": geom_type,
            "Nome": props.get('name', ''),
            "Descrição": props.get('description', ''),
            "Unidade Sanesul": "Sim" if props.get('is_sanesul') else "Não"
        }
        df_data.append(row)

    st.dataframe(pd.DataFrame(df_data), use_container_width=True)
else:
    st.info("Nenhum dado para exibir.")
