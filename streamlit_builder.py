import json
import os
from datetime import datetime
from typing import List, Dict, Any

class StreamlitUIBuilder:
    """Handler untuk fitur drag n drop Streamlit builder"""
    
    def __init__(self):
        self.components_dir = os.path.join(os.getcwd(), "streamlit_components")
        os.makedirs(self.components_dir, exist_ok=True)
        self.available_components = self.get_available_components()

    def get_available_components(self) -> List[Dict[str, Any]]:
        """Get list of available Streamlit components"""
        return [
            {
                'id': 'header',
                'name': 'Header',
                'icon': '📝',
                'category': 'text',
                'properties': {
                    'text': str,
                    'level': int,
                    'divider': bool
                }
            },
            {
                'id': 'button',
                'name': 'Button',
                'icon': '🔘',
                'category': 'input',
                'properties': {
                    'label': str,
                    'type': str,
                    'use_container_width': bool
                }
            },
            {
                'id': 'text_input',
                'name': 'Text Input',
                'icon': '🔤',
                'category': 'input',
                'properties': {
                    'label': str,
                    'placeholder': str,
                    'max_chars': int
                }
            },
            {
                'id': 'text_area',
                'name': 'Text Area',
                'icon': '📄',
                'category': 'input',
                'properties': {
                    'label': str,
                    'placeholder': str,
                    'height': int
                }
            },
            {
                'id': 'selectbox',
                'name': 'Select Box',
                'icon': '📋',
                'category': 'input',
                'properties': {
                    'label': str,
                    'options': list
                }
            },
            {
                'id': 'checkbox',
                'name': 'Checkbox',
                'icon': '☑️',
                'category': 'input',
                'properties': {
                    'label': str,
                    'value': bool
                }
            },
            {
                'id': 'file_uploader',
                'name': 'File Uploader',
                'icon': '📤',
                'category': 'input',
                'properties': {
                    'label': str,
                    'type': str,
                    'accept_multiple': bool
                }
            },
            {
                'id': 'columns',
                'name': 'Columns',
                'icon': '📊',
                'category': 'layout',
                'properties': {
                    'num_columns': int,
                    'gap': str
                }
            },
            {
                'id': 'expander',
                'name': 'Expander',
                'icon': '📂',
                'category': 'layout',
                'properties': {
                    'label': str,
                    'expanded': bool
                }
            },
            {
                'id': 'info_box',
                'name': 'Info Box',
                'icon': 'ℹ️',
                'category': 'display',
                'properties': {
                    'message': str,
                    'icon': str,
                    'type': str
                }
            }
        ]

    def create_ui_layout(self, project_name: str, components: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Create UI layout from components"""
        try:
            layout: Dict[str, Any] = {
                'project_name': project_name,
                'created_at': datetime.now().isoformat(),
                'components': components,
                'layout_type': 'streamlit'
            }

            # Create project-specific directory
            project_dir = os.path.join(self.components_dir, project_name.replace(' ', '_'))
            os.makedirs(project_dir, exist_ok=True)

            # Save layout as JSON
            layout_file = os.path.join(project_dir, 'layout.json')
            with open(layout_file, 'w') as f:
                json.dump(layout, f, indent=2)

            return {
                'success': True,
                'message': 'Layout berhasil dibuat',
                'layout_path': layout_file,
                'components_count': len(components)
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Error membuat layout: {str(e)}',
                'error': str(e)
            }

    def generate_app_code(self, components: List[Dict[str, Any]], project_name: str = "Generated App") -> str:
        """Generate Streamlit Python code from component definitions"""
        return self.generate_streamlit_code(project_name, components)

    def generate_streamlit_code(self, project_name: str, components: List[Dict[str, Any]]) -> str:
        """Generate Streamlit Python code from components"""
        code = f'''import streamlit as st

st.set_page_config(page_title="{project_name}", layout="wide")

# Sidebar
with st.sidebar:
    st.title("🎨 {project_name}")
    st.markdown("---")

# Main content
st.title("{project_name}")

'''
        
        for component in components:
            comp_type = component.get('type', 'header')
            props = component.get('properties', {})

            if comp_type == 'header':
                code += f'st.header("{props.get("text", "Header")}")\n'
            elif comp_type == 'button':
                code += f'if st.button("{props.get("label", "Click me")}"):\n    st.write("Button clicked!")\n'
            elif comp_type == 'text_input':
                code += f'name = st.text_input("{props.get("label", "Input")}")\n'
            elif comp_type == 'text_area':
                code += f'text = st.text_area("{props.get("label", "Text Area")}")\n'
            elif comp_type == 'selectbox':
                options = props.get('options', ['Option 1', 'Option 2'])
                code += f'option = st.selectbox("{props.get("label", "Select")}", {options})\n'
            elif comp_type == 'checkbox':
                code += f'agree = st.checkbox("{props.get("label", "I agree")}")\n'
            elif comp_type == 'file_uploader':
                code += f'uploaded_file = st.file_uploader("{props.get("label", "Choose file")}")\n'
            elif comp_type == 'columns':
                num_cols = props.get('num_columns', 2)
                code += f'col1, col2 = st.columns({num_cols})\nwith col1:\n    st.write("Column 1")\nwith col2:\n    st.write("Column 2")\n'
            elif comp_type == 'expander':
                code += f'with st.expander("{props.get("label", "Click to expand")}"):\n    st.write("Content")\n'
            elif comp_type == 'info_box':
                msg_type = props.get('type', 'info')
                code += f'st.{msg_type}("{props.get("message", "Message")}")\n'

        return code

    def save_streamlit_app(self, project_name: str, components: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate and save Streamlit app code"""
        try:
            code = self.generate_streamlit_code(project_name, components)

            project_dir = os.path.join(self.components_dir, project_name.replace(' ', '_'))
            os.makedirs(project_dir, exist_ok=True)

            app_file = os.path.join(project_dir, 'app.py')
            with open(app_file, 'w') as f:
                f.write(code)

            return {
                'success': True,
                'message': 'Streamlit app berhasil dibuat',
                'app_path': app_file,
                'code_preview': code[:500] + '...' if len(code) > 500 else code
            }

        except Exception as e:
            return {
                'success': False,
                'message': f'Error membuat app: {str(e)}',
                'error': str(e)
            }