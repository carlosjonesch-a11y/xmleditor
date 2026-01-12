"""
Editor de XML de Nota Fiscal Eletrônica
Aplicação Streamlit para edição dos valores da NF-e
"""

import streamlit as st
from xml_handler import (
    parse_xml,
    extract_nfe_info,
    update_valor_total,
    update_valores_nfe,
    extract_valores_detalhados,
    format_currency
)

# Configuração da página
st.set_page_config(
    page_title="Editor de NF-e",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# CSS personalizado para interface moderna e compacta
st.markdown("""
<style>
    /* Importa fonte */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    /* Tema geral */
    .stApp {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 50%, #1e3c72 100%);
    }
    
    /* Remove padding extra */
    .block-container {
        padding-top: 1rem;
        padding-bottom: 1rem;
        max-width: 1200px;
    }
    
    /* Cabeçalho compacto */
    .header {
        text-align: center;
        padding: 0.5rem 0 1rem 0;
        background: rgba(255,255,255,0.1);
        border-radius: 12px;
        margin-bottom: 1rem;
        backdrop-filter: blur(10px);
    }
    
    .header h1 {
        color: white;
        font-size: 1.8rem;
        font-weight: 700;
        margin: 0;
        text-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }
    
    .header p {
        color: rgba(255,255,255,0.8);
        font-size: 0.9rem;
        margin: 0.3rem 0 0 0;
    }
    
    /* Card principal */
    .main-card {
        background: white;
        border-radius: 16px;
        padding: 1.2rem;
        box-shadow: 0 10px 40px rgba(0,0,0,0.2);
        margin-bottom: 0.8rem;
    }
    
    /* Mini cards */
    .mini-card {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        border-radius: 10px;
        padding: 0.8rem;
        border-left: 3px solid #667eea;
        margin-bottom: 0.5rem;
    }
    
    .mini-card h4 {
        color: #667eea;
        font-size: 0.7rem;
        font-weight: 600;
        margin: 0 0 0.4rem 0;
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }
    
    .mini-card p {
        color: #2c3e50;
        font-size: 0.95rem;
        margin: 0;
        font-weight: 600;
    }
    
    .mini-card .small {
        font-size: 0.75rem;
        color: #7f8c8d;
        font-weight: 400;
    }
    
    /* Card de valor destaque */
    .value-highlight {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
        color: white;
    }
    
    .value-highlight .label {
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        opacity: 0.95;
        margin-bottom: 0.3rem;
        font-weight: 500;
    }
    
    .value-highlight .value {
        font-size: 1.8rem;
        font-weight: 700;
        text-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    
    /* Grid de informações */
    .info-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        gap: 0.5rem;
    }
    
    /* Seção */
    .section-title {
        color: white;
        font-size: 0.95rem;
        font-weight: 600;
        margin: 0.8rem 0 0.8rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 3px solid rgba(255,255,255,0.3);
        display: block;
        text-shadow: 0 2px 4px rgba(0,0,0,0.2);
    }
    
    /* Chave de acesso */
    .chave-box {
        background: #f8f9fa;
        border-radius: 8px;
        padding: 0.5rem 0.8rem;
        font-family: 'Courier New', monospace;
        font-size: 0.7rem;
        color: #495057;
        word-break: break-all;
        border: 1px dashed #dee2e6;
    }
    
    /* Botões compactos */
    .stButton > button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        font-size: 0.85rem;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
    }
    
    .stDownloadButton > button {
        background: linear-gradient(135deg, #00b09b 0%, #96c93d 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 600;
        font-size: 0.85rem;
    }
    
    /* Input compacto */
    .stNumberInput > div > div > input {
        border-radius: 8px;
        font-size: 1rem;
        padding: 0.4rem;
    }
    
    /* File uploader compacto */
    .stFileUploader {
        background: rgba(255,255,255,0.98);
        border-radius: 12px;
        padding: 0.8rem;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
    }
    
    .stFileUploader > div {
        padding: 0.5rem;
    }
    
    .stFileUploader label {
        color: #2c3e50 !important;
        font-weight: 600 !important;
    }
    
    /* Nome do arquivo e tamanho */
    .stFileUploader [data-testid="stFileUploaderFileName"] {
        color: #000000 !important;
        font-weight: 600 !important;
    }
    
    .stFileUploader [data-testid="stFileUploaderFileSize"] {
        color: #000000 !important;
    }
    
    .stFileUploader span {
        color: #000000 !important;
    }
    
    /* Botão Browse files */
    .stFileUploader button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.5rem 1.5rem !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
    }
    
    .stFileUploader button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4) !important;
    }
    
    /* Área de drag and drop */
    .stFileUploader [data-testid="stFileUploaderDropzone"] {
        background: #f8f9fa !important;
        border: 2px dashed #667eea !important;
        border-radius: 10px !important;
    }
    
    .stFileUploader [data-testid="stFileUploaderDropzoneInstructions"] {
        color: #495057 !important;
    }
    
    /* Métricas compactas */
    [data-testid="stMetricValue"] {
        font-size: 1.1rem;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: 0.7rem;
    }
    
    /* Alertas compactos */
    .stAlert {
        padding: 0.5rem 0.8rem;
        font-size: 0.8rem;
    }
    
    /* Tabela de valores */
    .valores-table {
        width: 100%;
        font-size: 0.8rem;
    }
    
    .valores-table td {
        padding: 0.3rem 0;
        border-bottom: 1px solid #f0f0f0;
    }
    
    .valores-table td:first-child {
        color: #6c757d;
    }
    
    .valores-table td:last-child {
        text-align: right;
        font-weight: 500;
        color: #212529;
    }
    
    /* Expander compacto */
    .streamlit-expanderHeader {
        font-size: 0.85rem;
        padding: 0.5rem;
    }
    
    /* Esconde elementos padrão */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Status badge */
    .status-badge {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 20px;
        font-size: 0.7rem;
        font-weight: 600;
    }
    
    .status-success {
        background: #d4edda;
        color: #155724;
    }
    
    .status-warning {
        background: #fff3cd;
        color: #856404;
    }
</style>
""", unsafe_allow_html=True)


def main():
    # Cabeçalho
    st.markdown("""
    <div class="header">
        <h1>📄 Editor de NF-e</h1>
        <p>Edite os valores da Nota Fiscal Eletrônica</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Inicializa estado da sessão
    if 'xml_content' not in st.session_state:
        st.session_state.xml_content = None
    if 'nfe_info' not in st.session_state:
        st.session_state.nfe_info = None
    if 'valores_detalhados' not in st.session_state:
        st.session_state.valores_detalhados = None
    if 'modified' not in st.session_state:
        st.session_state.modified = False
    if 'file_name' not in st.session_state:
        st.session_state.file_name = None
    if 'modified_xml' not in st.session_state:
        st.session_state.modified_xml = None
    
    # Layout principal em colunas
    col_upload, col_spacer = st.columns([3, 1])
    
    with col_upload:
        uploaded_file = st.file_uploader(
            "📁 Selecione o arquivo XML da NF-e",
            type=['xml'],
            help="Arraste ou clique para selecionar"
        )
    
    if uploaded_file is not None:
        # Lê o conteúdo do arquivo
        xml_content = uploaded_file.read()
        st.session_state.file_name = uploaded_file.name
        
        # Parse do XML
        root = parse_xml(xml_content)
        
        if root is None:
            st.error("❌ Erro ao ler o arquivo XML.")
            return
        
        st.session_state.xml_content = xml_content
        
        # Extrai informações
        info = extract_nfe_info(root)
        st.session_state.nfe_info = info
        
        # Extrai valores detalhados
        valores_det = extract_valores_detalhados(root)
        st.session_state.valores_detalhados = valores_det
        
        # Guarda valor original
        if 'valor_original' not in st.session_state:
            st.session_state.valor_original = info['valor_total']
        
        # Guarda valores originais detalhados
        if 'valores_originais' not in st.session_state:
            st.session_state.valores_originais = valores_det.copy()
        
        # Container principal
        st.markdown('<div class="main-card">', unsafe_allow_html=True)
        
        # Linha superior: Info básica + Valor Total
        col1, col2, col3 = st.columns([2, 2, 1.5])
        
        with col1:
            st.markdown('<div class="section-title">📋 Dados da Nota</div>', unsafe_allow_html=True)
            
            c1, c2, c3, c4 = st.columns(4)
            with c1:
                st.markdown(f'''
                <div class="mini-card">
                    <h4>Número</h4>
                    <p>{info['numero'] or 'N/A'}</p>
                </div>
                ''', unsafe_allow_html=True)
            with c2:
                st.markdown(f'''
                <div class="mini-card">
                    <h4>Série</h4>
                    <p>{info['serie'] or 'N/A'}</p>
                </div>
                ''', unsafe_allow_html=True)
            with c3:
                st.markdown(f'''
                <div class="mini-card">
                    <h4>Modelo</h4>
                    <p>{info['modelo'] or '55'}</p>
                </div>
                ''', unsafe_allow_html=True)
            with c4:
                st.markdown(f'''
                <div class="mini-card">
                    <h4>Itens</h4>
                    <p>{info['qtd_itens']}</p>
                </div>
                ''', unsafe_allow_html=True)
            
            # Data e Natureza
            c1, c2 = st.columns(2)
            with c1:
                st.markdown(f'''
                <div class="mini-card">
                    <h4>📅 Data Emissão</h4>
                    <p>{info['data_emissao'] or 'N/A'}</p>
                </div>
                ''', unsafe_allow_html=True)
            with c2:
                nat_op = info['natureza_operacao'] or 'N/A'
                if len(nat_op) > 30:
                    nat_op = nat_op[:30] + '...'
                st.markdown(f'''
                <div class="mini-card">
                    <h4>📝 Natureza Operação</h4>
                    <p class="small">{nat_op}</p>
                </div>
                ''', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="section-title">🏢 Emitente / 👤 Destinatário</div>', unsafe_allow_html=True)
            
            # Emitente
            nome_emit = info['nome_emitente'] or 'N/A'
            if len(nome_emit) > 35:
                nome_emit = nome_emit[:35] + '...'
            
            st.markdown(f'''
            <div class="mini-card">
                <h4>Emitente</h4>
                <p>{nome_emit}</p>
                <p class="small">CNPJ: {info['cnpj_emitente'] or 'N/A'} | IE: {info['ie_emitente'] or 'N/A'}</p>
                <p class="small">📍 {info['municipio_emitente'] or ''} - {info['uf_emitente'] or ''}</p>
            </div>
            ''', unsafe_allow_html=True)
            
            # Destinatário
            nome_dest = info['nome_destinatario'] or 'N/A'
            if len(nome_dest) > 35:
                nome_dest = nome_dest[:35] + '...'
            
            st.markdown(f'''
            <div class="mini-card">
                <h4>Destinatário</h4>
                <p>{nome_dest}</p>
                <p class="small">CPF/CNPJ: {info['cnpj_destinatario'] or 'N/A'}</p>
                <p class="small">📍 {info['municipio_destinatario'] or ''} - {info['uf_destinatario'] or ''}</p>
            </div>
            ''', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="section-title">💰 Valor Total</div>', unsafe_allow_html=True)
            st.markdown(f'''
            <div class="value-highlight">
                <div class="label">Total da NF-e</div>
                <div class="value">{format_currency(info['valor_total'] or 0)}</div>
            </div>
            ''', unsafe_allow_html=True)
            
            if info['protocolo']:
                st.markdown(f'''
                <div class="mini-card" style="margin-top: 0.5rem;">
                    <h4>🔐 Protocolo</h4>
                    <p class="small">{info['protocolo']}</p>
                </div>
                ''', unsafe_allow_html=True)
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        # Segunda linha: Valores detalhados + Edição
        col1, col2 = st.columns([1.5, 1])
        
        with col1:
            st.markdown('<div class="main-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">📊 Composição dos Valores</div>', unsafe_allow_html=True)
            
            c1, c2, c3 = st.columns(3)
            
            with c1:
                st.markdown(f'''
                <div class="mini-card">
                    <h4>📦 Produtos</h4>
                    <p>{format_currency(info['valor_produtos'] or 0)}</p>
                </div>
                ''', unsafe_allow_html=True)
                
                st.markdown(f'''
                <div class="mini-card">
                    <h4>🚚 Frete</h4>
                    <p>{format_currency(info['valor_frete'] or 0)}</p>
                </div>
                ''', unsafe_allow_html=True)
            
            with c2:
                st.markdown(f'''
                <div class="mini-card">
                    <h4>💲 ICMS</h4>
                    <p>{format_currency(info['valor_icms'] or 0)}</p>
                </div>
                ''', unsafe_allow_html=True)
                
                st.markdown(f'''
                <div class="mini-card">
                    <h4>🏷️ Desconto</h4>
                    <p>{format_currency(info['valor_desconto'] or 0)}</p>
                </div>
                ''', unsafe_allow_html=True)
            
            with c3:
                st.markdown(f'''
                <div class="mini-card">
                    <h4>📋 PIS</h4>
                    <p>{format_currency(info['valor_pis'] or 0)}</p>
                </div>
                ''', unsafe_allow_html=True)
                
                st.markdown(f'''
                <div class="mini-card">
                    <h4>📋 COFINS</h4>
                    <p>{format_currency(info['valor_cofins'] or 0)}</p>
                </div>
                ''', unsafe_allow_html=True)
            
            # Chave de acesso
            if info['chave_acesso']:
                st.markdown(f'''
                <div style="margin-top: 0.5rem;">
                    <span style="font-size: 0.7rem; color: #6c757d; font-weight: 600;">🔑 CHAVE DE ACESSO</span>
                    <div class="chave-box">{info['chave_acesso']}</div>
                </div>
                ''', unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="main-card">', unsafe_allow_html=True)
            st.markdown('<div class="section-title">✏️ Editar Valores</div>', unsafe_allow_html=True)
            
            # Obtém valores detalhados
            valores_det = st.session_state.valores_detalhados or {}
            
            st.markdown('<p style="font-size: 0.75rem; color: #6c757d; margin-bottom: 0.5rem;">📦 <b>Valores do Item</b></p>', unsafe_allow_html=True)
            
            c1, c2 = st.columns(2)
            with c1:
                novo_vUnCom = st.number_input(
                    "Valor Unitário Comercial",
                    min_value=0.0,
                    value=valores_det.get('vUnCom') or 0.0,
                    step=0.01,
                    format="%.6f",
                    key="vUnCom"
                )
            with c2:
                novo_vUnTrib = st.number_input(
                    "Valor Unitário Tributável",
                    min_value=0.0,
                    value=valores_det.get('vUnTrib') or 0.0,
                    step=0.01,
                    format="%.6f",
                    key="vUnTrib"
                )
            
            c1, c2 = st.columns(2)
            with c1:
                novo_vProd_item = st.number_input(
                    "Valor Produto (Item)",
                    min_value=0.0,
                    value=valores_det.get('vProd_item') or 0.0,
                    step=0.01,
                    format="%.2f",
                    key="vProd_item"
                )
            with c2:
                novo_vItem = st.number_input(
                    "Valor do Item",
                    min_value=0.0,
                    value=valores_det.get('vItem') or 0.0,
                    step=0.01,
                    format="%.2f",
                    key="vItem"
                )
            
            st.markdown('<p style="font-size: 0.75rem; color: #6c757d; margin-bottom: 0.5rem; margin-top: 0.5rem;">💰 <b>Totais da Nota</b></p>', unsafe_allow_html=True)
            
            c1, c2 = st.columns(2)
            with c1:
                novo_vProd_total = st.number_input(
                    "Total Produtos",
                    min_value=0.0,
                    value=valores_det.get('vProd_total') or 0.0,
                    step=0.01,
                    format="%.2f",
                    key="vProd_total"
                )
            with c2:
                novo_vNF = st.number_input(
                    "Valor Total NF",
                    min_value=0.0,
                    value=valores_det.get('vNF') or 0.0,
                    step=0.01,
                    format="%.2f",
                    key="vNF"
                )
            
            c1, c2 = st.columns(2)
            
            with c1:
                if st.button("🔄 Aplicar Todos", use_container_width=True):
                    novos_valores = {
                        'vUnCom': novo_vUnCom,
                        'vUnTrib': novo_vUnTrib,
                        'vProd_item': novo_vProd_item,
                        'vItem': novo_vItem,
                        'vProd_total': novo_vProd_total,
                        'vNF': novo_vNF
                    }
                    modified_xml = update_valores_nfe(st.session_state.xml_content, novos_valores)
                    if modified_xml:
                        st.session_state.modified = True
                        st.session_state.modified_xml = modified_xml
                        st.session_state.nfe_info['valor_total'] = novo_vNF
                        st.session_state.valores_detalhados = novos_valores
                        st.success("✅ Valores alterados!")
                        st.balloons()
                    else:
                        st.error("❌ Erro!")
            
            with c2:
                if st.session_state.modified and st.session_state.modified_xml:
                    # Mantém o nome original do arquivo
                    original_name = st.session_state.file_name
                    
                    st.download_button(
                        label="⬇️ Baixar",
                        data=st.session_state.modified_xml,
                        file_name=original_name,
                        mime="application/xml",
                        use_container_width=True
                    )
            
            # Comparação
            if st.session_state.modified:
                valores_originais = st.session_state.get('valores_originais', {})
                valor_original = valores_originais.get('vNF', 0) or 0
                diferenca = novo_vNF - valor_original
                
                st.markdown("---")
                st.markdown(f'''
                <div style="font-size: 0.8rem;">
                    <table class="valores-table">
                        <tr><td>Original:</td><td>{format_currency(valor_original)}</td></tr>
                        <tr><td>Novo:</td><td>{format_currency(novo_vNF)}</td></tr>
                        <tr><td>Diferença:</td><td style="color: {'#28a745' if diferenca >= 0 else '#dc3545'};">{'+' if diferenca >= 0 else ''}{format_currency(diferenca)}</td></tr>
                    </table>
                </div>
                ''', unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)
    
    else:
        # Estado inicial
        st.markdown("""
        <div class="main-card" style="text-align: center; padding: 2rem;">
            <h3 style="color: #495057; margin-bottom: 0.5rem;">👆 Selecione um arquivo XML</h3>
            <p style="color: #6c757d; font-size: 0.9rem;">
                Faça upload de uma Nota Fiscal Eletrônica (NF-e)
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.expander("ℹ️ Como usar"):
            st.markdown("""
            1. **Upload**: Selecione um arquivo XML de NF-e
            2. **Visualize**: Confira os dados da nota
            3. **Edite**: Altere o valor total
            4. **Baixe**: Download do arquivo modificado
            """)
    
    # Footer compacto
    st.markdown("""
    <div style="text-align: center; padding: 0.5rem; color: rgba(255,255,255,0.6); font-size: 0.7rem;">
        📄 Editor de NF-e | Apenas para testes
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
