"""
Módulo para manipulação de arquivos XML de Nota Fiscal Eletrônica (NF-e)
Usando xml.etree.ElementTree (biblioteca nativa)
"""

import xml.etree.ElementTree as ET
from typing import Optional, Dict, Any
import re


# Namespaces padrão da NF-e
NAMESPACES = {
    'nfe': 'http://www.portalfiscal.inf.br/nfe'
}


def parse_xml(xml_content: bytes) -> Optional[ET.Element]:
    """
    Faz o parsing do conteúdo XML.
    
    Args:
        xml_content: Conteúdo do arquivo XML em bytes
        
    Returns:
        Elemento raiz do XML ou None se inválido
    """
    try:
        # Remove BOM se existir
        if xml_content.startswith(b'\xef\xbb\xbf'):
            xml_content = xml_content[3:]
        
        # Decodifica para string
        xml_str = xml_content.decode('utf-8')
        
        # Parse do XML
        root = ET.fromstring(xml_str)
        
        return root
    except ET.ParseError:
        return None


def detect_namespace(root: ET.Element) -> Dict[str, str]:
    """
    Detecta o namespace do XML da NF-e.
    
    Args:
        root: Elemento raiz do XML
        
    Returns:
        Dicionário com namespaces
    """
    # Pega o tag do elemento raiz para extrair namespace
    tag = root.tag
    if tag.startswith('{'):
        ns_end = tag.find('}')
        namespace = tag[1:ns_end]
        return {'nfe': namespace}
    
    return NAMESPACES


def extract_nfe_info(root: ET.Element) -> Dict[str, Any]:
    """
    Extrai informações principais da NF-e.
    
    Args:
        root: Elemento raiz do XML
        
    Returns:
        Dicionário com informações da nota
    """
    ns = detect_namespace(root)
    ns_uri = ns.get('nfe', NAMESPACES['nfe'])
    
    info = {
        'numero': None,
        'serie': None,
        'data_emissao': None,
        'natureza_operacao': None,
        'modelo': None,
        'cnpj_emitente': None,
        'nome_emitente': None,
        'ie_emitente': None,
        'uf_emitente': None,
        'municipio_emitente': None,
        'cnpj_destinatario': None,
        'nome_destinatario': None,
        'ie_destinatario': None,
        'uf_destinatario': None,
        'municipio_destinatario': None,
        'valor_total': None,
        'valor_produtos': None,
        'valor_desconto': None,
        'valor_frete': None,
        'valor_icms': None,
        'valor_pis': None,
        'valor_cofins': None,
        'qtd_itens': 0,
        'chave_acesso': None,
        'protocolo': None,
        'is_valid_nfe': False
    }
    
    try:
        # Registra namespace para buscas
        ET.register_namespace('', ns_uri)
        
        # Procura infNFe
        inf_nfe = None
        for elem in root.iter():
            if 'infNFe' in elem.tag:
                inf_nfe = elem
                break
        
        if inf_nfe is not None:
            info['is_valid_nfe'] = True
            
            # Chave de acesso
            chave = inf_nfe.get('Id', '')
            if chave.startswith('NFe'):
                info['chave_acesso'] = chave[3:]
            else:
                info['chave_acesso'] = chave
            
            # Busca elementos por iteração
            for elem in inf_nfe.iter():
                tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
                
                # Identificação
                if tag == 'nNF' and info['numero'] is None:
                    info['numero'] = elem.text
                elif tag == 'serie' and info['serie'] is None:
                    info['serie'] = elem.text
                elif tag == 'dhEmi' and info['data_emissao'] is None:
                    info['data_emissao'] = elem.text[:10] if elem.text else None
                elif tag == 'natOp' and info['natureza_operacao'] is None:
                    info['natureza_operacao'] = elem.text
                elif tag == 'mod' and info['modelo'] is None:
                    info['modelo'] = elem.text
            
            # Conta quantidade de itens (det)
            for elem in inf_nfe.iter():
                tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
                if tag == 'det':
                    info['qtd_itens'] += 1
            
            # Emitente
            for elem in inf_nfe.iter():
                tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
                
                # Verifica se está dentro de emit
                if tag == 'emit':
                    for child in elem.iter():
                        child_tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
                        if child_tag == 'CNPJ' and info['cnpj_emitente'] is None:
                            info['cnpj_emitente'] = format_cnpj(child.text)
                        elif child_tag == 'xNome' and info['nome_emitente'] is None:
                            info['nome_emitente'] = child.text
                        elif child_tag == 'IE' and info['ie_emitente'] is None:
                            info['ie_emitente'] = child.text
                        elif child_tag == 'UF' and info['uf_emitente'] is None:
                            info['uf_emitente'] = child.text
                        elif child_tag == 'xMun' and info['municipio_emitente'] is None:
                            info['municipio_emitente'] = child.text
                    break
            
            # Destinatário
            for elem in inf_nfe.iter():
                tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
                
                if tag == 'dest':
                    for child in elem.iter():
                        child_tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
                        if child_tag == 'CNPJ' and info['cnpj_destinatario'] is None:
                            info['cnpj_destinatario'] = format_cnpj(child.text)
                        elif child_tag == 'CPF' and info['cnpj_destinatario'] is None:
                            info['cnpj_destinatario'] = format_cpf(child.text)
                        elif child_tag == 'xNome' and info['nome_destinatario'] is None:
                            info['nome_destinatario'] = child.text
                        elif child_tag == 'IE' and info['ie_destinatario'] is None:
                            info['ie_destinatario'] = child.text
                        elif child_tag == 'UF' and info['uf_destinatario'] is None:
                            info['uf_destinatario'] = child.text
                        elif child_tag == 'xMun' and info['municipio_destinatario'] is None:
                            info['municipio_destinatario'] = child.text
                    break
            
            # Totais - procura vNF dentro de ICMSTot
            for elem in inf_nfe.iter():
                tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
                
                if tag == 'ICMSTot':
                    for child in elem.iter():
                        child_tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
                        if child_tag == 'vNF':
                            info['valor_total'] = float(child.text) if child.text else 0.0
                        elif child_tag == 'vProd':
                            info['valor_produtos'] = float(child.text) if child.text else 0.0
                        elif child_tag == 'vDesc':
                            info['valor_desconto'] = float(child.text) if child.text else 0.0
                        elif child_tag == 'vFrete':
                            info['valor_frete'] = float(child.text) if child.text else 0.0
                        elif child_tag == 'vICMS':
                            info['valor_icms'] = float(child.text) if child.text else 0.0
                        elif child_tag == 'vPIS':
                            info['valor_pis'] = float(child.text) if child.text else 0.0
                        elif child_tag == 'vCOFINS':
                            info['valor_cofins'] = float(child.text) if child.text else 0.0
                    break
            
            # Protocolo de autorização
            for elem in root.iter():
                tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
                if tag == 'nProt':
                    info['protocolo'] = elem.text
                    break
    
    except Exception as e:
        print(f"Erro ao extrair informações: {e}")
    
    return info


def update_valor_total(xml_content: bytes, novo_valor: float) -> Optional[bytes]:
    """
    Atualiza o valor total da NF-e usando manipulação de string/regex.
    Preserva a estrutura original do XML.
    
    Args:
        xml_content: Conteúdo original do XML em bytes
        novo_valor: Novo valor total
        
    Returns:
        Novo conteúdo XML em bytes ou None se falhar
    """
    try:
        # Remove BOM se existir
        if xml_content.startswith(b'\xef\xbb\xbf'):
            has_bom = True
            xml_content = xml_content[3:]
        else:
            has_bom = False
        
        # Converte para string
        xml_str = xml_content.decode('utf-8')
        
        # Usa regex para encontrar e substituir o vNF dentro de ICMSTot
        # Padrão: <vNF>valor</vNF>
        pattern = r'(<ICMSTot>.*?<vNF>)([\d.]+)(</vNF>.*?</ICMSTot>)'
        
        def replace_vnf(match):
            return f"{match.group(1)}{novo_valor:.2f}{match.group(3)}"
        
        new_xml_str = re.sub(pattern, replace_vnf, xml_str, flags=re.DOTALL)
        
        # Verifica se houve alteração
        if new_xml_str == xml_str:
            # Tenta padrão alternativo sem verificar ICMSTot
            pattern2 = r'(<vNF>)([\d.]+)(</vNF>)'
            new_xml_str = re.sub(pattern2, lambda m: f"{m.group(1)}{novo_valor:.2f}{m.group(3)}", xml_str)
        
        # Converte de volta para bytes
        new_content = new_xml_str.encode('utf-8')
        
        # Adiciona BOM se tinha originalmente
        if has_bom:
            new_content = b'\xef\xbb\xbf' + new_content
        
        return new_content
    
    except Exception as e:
        print(f"Erro ao atualizar valor: {e}")
        return None


def update_valores_nfe(xml_content: bytes, valores: Dict[str, float]) -> Optional[bytes]:
    """
    Atualiza múltiplos valores da NF-e usando manipulação de string/regex.
    Preserva a estrutura original do XML.
    
    Args:
        xml_content: Conteúdo original do XML em bytes
        valores: Dicionário com os valores a atualizar:
            - vUnCom: Valor unitário comercial
            - vProd_item: Valor do produto no item
            - vUnTrib: Valor unitário tributável
            - vItem: Valor do item
            - vProd_total: Valor total dos produtos (ICMSTot)
            - vNF: Valor total da NF
        
    Returns:
        Novo conteúdo XML em bytes ou None se falhar
    """
    try:
        # Remove BOM se existir
        if xml_content.startswith(b'\xef\xbb\xbf'):
            has_bom = True
            xml_content = xml_content[3:]
        else:
            has_bom = False
        
        # Converte para string
        xml_str = xml_content.decode('utf-8')
        
        # Atualiza vUnCom (valor unitário comercial) - usa 6 casas decimais
        if 'vUnCom' in valores:
            pattern = r'(<vUnCom>)([\d.]+)(</vUnCom>)'
            xml_str = re.sub(pattern, lambda m: f"{m.group(1)}{valores['vUnCom']:.6f}{m.group(3)}", xml_str)
        
        # Atualiza vUnTrib (valor unitário tributável) - usa 6 casas decimais
        if 'vUnTrib' in valores:
            pattern = r'(<vUnTrib>)([\d.]+)(</vUnTrib>)'
            xml_str = re.sub(pattern, lambda m: f"{m.group(1)}{valores['vUnTrib']:.6f}{m.group(3)}", xml_str)
        
        # Atualiza vProd do item (dentro de <det>) - usa 2 casas decimais
        if 'vProd_item' in valores:
            # Encontra e substitui o vProd dentro de <det>...</det>
            def replace_vprod_det(match):
                det_content = match.group(0)
                # Substitui apenas o vProd dentro de <prod>
                det_content = re.sub(
                    r'(<prod>.*?<vProd>)([\d.]+)(</vProd>.*?</prod>)',
                    lambda m: f"{m.group(1)}{valores['vProd_item']:.2f}{m.group(3)}",
                    det_content,
                    flags=re.DOTALL
                )
                return det_content
            xml_str = re.sub(r'<det\s+nItem="[^"]*">.*?</det>', replace_vprod_det, xml_str, flags=re.DOTALL)
        
        # Atualiza vItem (dentro de <det>) - usa 2 casas decimais
        if 'vItem' in valores:
            def replace_vitem_det(match):
                det_content = match.group(0)
                det_content = re.sub(
                    r'(<vItem>)([\d.]+)(</vItem>)',
                    lambda m: f"{m.group(1)}{valores['vItem']:.2f}{m.group(3)}",
                    det_content
                )
                return det_content
            xml_str = re.sub(r'<det\s+nItem="[^"]*">.*?</det>', replace_vitem_det, xml_str, flags=re.DOTALL)
        
        # Atualiza vProd dentro de ICMSTot - usa 2 casas decimais
        if 'vProd_total' in valores:
            pattern = r'(<ICMSTot>.*?<vProd>)([\d.]+)(</vProd>.*?</ICMSTot>)'
            xml_str = re.sub(pattern, lambda m: f"{m.group(1)}{valores['vProd_total']:.2f}{m.group(3)}", xml_str, flags=re.DOTALL)
        
        # Atualiza vNF dentro de ICMSTot - usa 2 casas decimais
        if 'vNF' in valores:
            pattern = r'(<ICMSTot>.*?<vNF>)([\d.]+)(</vNF>.*?</ICMSTot>)'
            xml_str = re.sub(pattern, lambda m: f"{m.group(1)}{valores['vNF']:.2f}{m.group(3)}", xml_str, flags=re.DOTALL)
        
        # Converte de volta para bytes
        new_content = xml_str.encode('utf-8')
        
        # Adiciona BOM se tinha originalmente
        if has_bom:
            new_content = b'\xef\xbb\xbf' + new_content
        
        return new_content
    
    except Exception as e:
        print(f"Erro ao atualizar valores: {e}")
        return None


def extract_valores_detalhados(root: ET.Element) -> Dict[str, Any]:
    """
    Extrai os valores detalhados do item da NF-e.
    
    Args:
        root: Elemento raiz do XML
        
    Returns:
        Dicionário com os valores detalhados
    """
    ns = detect_namespace(root)
    
    valores = {
        'vUnCom': None,      # Valor unitário comercial
        'vProd_item': None,  # Valor do produto no item
        'vUnTrib': None,     # Valor unitário tributável
        'vItem': None,       # Valor do item
        'vProd_total': None, # Valor total dos produtos (ICMSTot)
        'vNF': None          # Valor total da NF
    }
    
    try:
        # Procura infNFe
        inf_nfe = None
        for elem in root.iter():
            if 'infNFe' in elem.tag:
                inf_nfe = elem
                break
        
        if inf_nfe is not None:
            # Busca valores dentro do item (det)
            for elem in inf_nfe.iter():
                tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
                
                if tag == 'det':
                    for child in elem.iter():
                        child_tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
                        
                        if child_tag == 'vUnCom' and valores['vUnCom'] is None:
                            valores['vUnCom'] = float(child.text) if child.text else 0.0
                        elif child_tag == 'vUnTrib' and valores['vUnTrib'] is None:
                            valores['vUnTrib'] = float(child.text) if child.text else 0.0
                        elif child_tag == 'vItem' and valores['vItem'] is None:
                            valores['vItem'] = float(child.text) if child.text else 0.0
                    
                    # Busca vProd dentro de prod (no item)
                    for prod in elem.iter():
                        prod_tag = prod.tag.split('}')[-1] if '}' in prod.tag else prod.tag
                        if prod_tag == 'prod':
                            for prod_child in prod.iter():
                                prod_child_tag = prod_child.tag.split('}')[-1] if '}' in prod_child.tag else prod_child.tag
                                if prod_child_tag == 'vProd' and valores['vProd_item'] is None:
                                    valores['vProd_item'] = float(prod_child.text) if prod_child.text else 0.0
                            break
                    break  # Pega apenas o primeiro item
            
            # Busca valores em ICMSTot
            for elem in inf_nfe.iter():
                tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
                
                if tag == 'ICMSTot':
                    for child in elem.iter():
                        child_tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
                        if child_tag == 'vProd' and valores['vProd_total'] is None:
                            valores['vProd_total'] = float(child.text) if child.text else 0.0
                        elif child_tag == 'vNF' and valores['vNF'] is None:
                            valores['vNF'] = float(child.text) if child.text else 0.0
                    break
    
    except Exception as e:
        print(f"Erro ao extrair valores detalhados: {e}")
    
    return valores


def format_cnpj(cnpj: str) -> str:
    """Formata um CNPJ."""
    if not cnpj:
        return ""
    cnpj = re.sub(r'\D', '', cnpj)
    if len(cnpj) == 14:
        return f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}/{cnpj[8:12]}-{cnpj[12:]}"
    return cnpj


def format_cpf(cpf: str) -> str:
    """Formata um CPF."""
    if not cpf:
        return ""
    cpf = re.sub(r'\D', '', cpf)
    if len(cpf) == 11:
        return f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}-{cpf[9:]}"
    return cpf


def format_currency(value: float) -> str:
    """Formata um valor como moeda brasileira."""
    if value is None:
        return "R$ 0,00"
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
