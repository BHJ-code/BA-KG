#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Knowledge-graph node and relation type normalization.

Maps variant type labels to a small set of canonical node and relation types.
"""

import re
from typing import Dict, Set, Optional

# ==================== Standard node types ====================

# Core node types (8 canonical types)
STANDARD_NODE_TYPES: Set[str] = {
    'chemical',    
    'disease',     
    'gene',         
    'location',     
    'microbiota',    
    'pathway',       
    'protein',      
    'biological_context',  
}

# Node type mapping (variants → 8 core types)
NODE_TYPE_MAPPING: Dict[str, str] = {
    # ========== chemical ==========
    'chemical_compound': 'chemical',
    'compound': 'chemical',
    'molecule': 'chemical',
    'metabolite': 'chemical',
    'amino_acid': 'chemical',

    # ========== protein ==========
    'receptor': 'protein',
    'kinase': 'protein',
    'factor': 'protein',
    'synthase': 'protein',
    'reductase': 'protein',
    'enzyme': 'protein',
    'transporter': 'protein',

    # ========== location ==========
    'tissue': 'location',
    'organ': 'location',
    'cell': 'location',
    'compartment': 'location',
    'cell_type': 'location',
    'cell_line': 'location',

    # ========== disease ==========
    'disorder': 'disease',
    'syndrome': 'disease',
    'pathology': 'disease',

    # ========== pathway ==========
    'signaling': 'pathway',
    'metabolic_pathway': 'pathway',
    'signaling_pathway': 'pathway',

    # ========== biological_context ==========
    'phenomenon': 'biological_context',  # legacy label
    'biological_context': 'biological_context',
    'effect': 'biological_context',
    'response': 'biological_context',
    'phenotype': 'biological_context',
    'trait': 'biological_context',
    'characteristic': 'biological_context',
    'process': 'biological_context',
    'function': 'biological_context',
    'activity': 'biological_context',
    'mechanism': 'biological_context',
    'procedure': 'biological_context',
    'treatment': 'biological_context',
    'therapy': 'biological_context',
    'intervention': 'biological_context',
    'role': 'biological_context',
    'unknown': 'biological_context',
    'entity': 'biological_context',

    # ========== microbiota ==========
    'microorganism': 'microbiota',
    'bacteria': 'microbiota',
    'microbe': 'microbiota',
}

# ==================== Standard relation types ====================

# Core relation types (10 canonical types)
STANDARD_RELATION_TYPES: Set[str] = {
    # Regulation (3)
    'inhibits',           # inhibition / decrease / down-regulation
    'promotes',           # promotion / increase / up-regulation / activation
    'modulates',          # modulation / influence

    # Association (1)
    'associated_with',    # association / participation

    # Spatial (1)
    'located_in',         # location / observation / expression

    # Pathway (1)
    'involve_pathway',    # involves pathway

    # Targeting (1)
    'targets',            # targeting / binding / interaction

    # Conversion (1)
    'converts_to',        # conversion / production / metabolism

    # Treatment (1)
    'treats',             # treatment / prevention / protection

    # Causation (1)
    'causes',             # causation / triggering
}

# Relation type mapping (variants → 10 core types)
RELATION_TYPE_MAPPING: Dict[str, str] = {
    # ========== inhibits ==========
    'inhibit': 'inhibits',
    'inhibited_by': 'inhibits',
    'inhibition': 'inhibits',
    'suppress': 'inhibits',
    'suppresses': 'inhibits',
    'repress': 'inhibits',
    'represses': 'inhibits',
    'reduce': 'inhibits',
    'reduces': 'inhibits',
    'decrease': 'inhibits',
    'decreases': 'inhibits',
    'down-regulate': 'inhibits',
    'down_regulates': 'inhibits',
    'downregulates': 'inhibits',
    'down regulates': 'inhibits',
    'downregulation': 'inhibits',
    'down-regulating': 'inhibits',
    'negatively_regulates': 'inhibits',
    'negatively regulates': 'inhibits',
    'blocks': 'inhibits',
    'block': 'inhibits',
    'alleviates': 'inhibits',
    'ameliorates': 'inhibits',
    'attenuates': 'inhibits',
    'mitigates': 'inhibits',

    # ========== promotes ==========
    'promote': 'promotes',
    'activate': 'promotes',
    'activates': 'promotes',
    'activated_by': 'promotes',
    'activation': 'promotes',
    'induce': 'promotes',
    'induces': 'promotes',
    'induced': 'promotes',
    'induction': 'promotes',
    'increase': 'promotes',
    'increases': 'promotes',
    'up-regulate': 'promotes',
    'up_regulates': 'promotes',
    'upregulates': 'promotes',
    'up-regulates': 'promotes',
    'up regulates': 'promotes',
    'upregulation': 'promotes',
    'up-regulating': 'promotes',
    'upregulated': 'promotes',
    'enhance': 'promotes',
    'enhances': 'promotes',
    'stimulate': 'promotes',
    'stimulates': 'promotes',
    'stimulation': 'promotes',
    'positively_regulates': 'promotes',
    'positively regulates': 'promotes',
    'improves': 'promotes',
    'restores': 'promotes',
    'exacerbates': 'promotes',

    # ========== modulates ==========
    'modulate': 'modulates',
    'regulate': 'modulates',
    'regulates': 'modulates',
    'regulated_by': 'modulates',
    'regulation': 'modulates',
    'control': 'modulates',
    'controls': 'modulates',
    'dysregulates': 'modulates',
    'dysregulate': 'modulates',
    'mediates': 'modulates',
    'mediate': 'modulates',
    'affects': 'modulates',
    'affect': 'modulates',
    'influences': 'modulates',
    'influence': 'modulates',
    'alters': 'modulates',
    'alter': 'modulates',
    'reverses': 'modulates',

    # ========== associated_with ==========
    'associated with': 'associated_with',
    'correlated_with': 'associated_with',
    'correlates_with': 'associated_with',
    'linked_to': 'associated_with',
    'linked with': 'associated_with',
    'related_to': 'associated_with',
    'involved_in': 'associated_with',
    'participates_in': 'associated_with',
    'participate in': 'associated_with',

    # ========== located_in ==========
    'located in': 'located_in',
    'found_in': 'located_in',
    'localized_in': 'located_in',
    'resides_in': 'located_in',
    'exists_in': 'located_in',
    'observed_in': 'located_in',
    'observed in': 'located_in',
    'detected_in': 'located_in',
    'expressed_in': 'located_in',
    'expressed in': 'located_in',

    # ========== involve_pathway ==========
    'involves_pathway': 'involve_pathway',
    'involves path': 'involve_pathway',
    'part_of': 'involve_pathway',
    'participates_in_pathway': 'involve_pathway',

    # ========== targets ==========
    'target': 'targets',
    'targeted_by': 'targets',
    'target_of': 'targets',
    'binds': 'targets',
    'binds to': 'targets',
    'binds_to': 'targets',
    'bind': 'targets',
    'interacts_with': 'targets',
    'interact_with': 'targets',
    'interacts with': 'targets',
    'interaction': 'targets',
    'ligand_for': 'targets',
    'receptor_for': 'targets',
    'substrate_for': 'targets',
    'acts_as_ligand_for': 'targets',

    # ========== converts_to ==========
    'converted_to': 'converts_to',
    'converts to': 'converts_to',
    'converts': 'converts_to',
    'convert': 'converts_to',
    'transform_to': 'converts_to',
    'transforms_to': 'converts_to',
    'transforms': 'converts_to',
    'metabolized_to': 'converts_to',
    'metabolized to': 'converts_to',
    'metabolize': 'converts_to',
    'metabolizes': 'converts_to',
    'produced_by': 'converts_to',
    'produce': 'converts_to',
    'produces': 'converts_to',
    'produced by': 'converts_to',
    'generates': 'converts_to',
    'generate': 'converts_to',
    'synthesized_from': 'converts_to',
    'derived_from': 'converts_to',
    'encodes': 'converts_to',
    'catalyzes': 'converts_to',
    'catalyze': 'converts_to',
    'catalyses': 'converts_to',

    # ========== treats ==========
    'treat': 'treats',
    'treatment_for': 'treats',
    'therapeutic_for': 'treats',
    'used_for': 'treats',
    'administered_for': 'treats',
    'prevents': 'treats',
    'prevent': 'treats',
    'protects_against': 'treats',
    'protect_against': 'treats',
    'protects against': 'treats',
    'protect against': 'treats',
    'protective_effect': 'treats',
    'protects': 'treats',

    # ========== causes ==========
    'cause': 'causes',
    'triggers': 'causes',
    'trigger': 'causes',
    'leads_to': 'causes',
    'lead_to': 'causes',
    'leads to': 'causes',
    'results_in': 'causes',
    'results in': 'causes',
}

# ==================== Normalization ====================

def normalize_node_type(node_type: str) -> str:
    """
    Normalize a node type label.

    Args:
        node_type: Raw node type string

    Returns:
        Canonical node type
    """
    if not node_type:
        return 'biological_context'

    original_label = str(node_type).strip()

    # Strip Entity__ prefix
    original_label = re.sub(r'^Entity_+', '', original_label)
    original_label = original_label.rstrip('_')

    # Non-alphanumeric → underscore
    label = re.sub(r'[^a-zA-Z0-9_]', '_', original_label)
    label = label.rstrip('_')

    if label and not label[0].isalpha():
        label = "Entity_" + label
    if not label:
        label = "biological_context"

    label_lower = label.lower()

    # Relation type misused as node type
    if label_lower in [r.lower() for r in STANDARD_RELATION_TYPES]:
        return 'biological_context'

    if label_lower in [t.lower() for t in STANDARD_NODE_TYPES]:
        for std_type in STANDARD_NODE_TYPES:
            if std_type.lower() == label_lower:
                return std_type

    if label_lower in NODE_TYPE_MAPPING:
        return NODE_TYPE_MAPPING[label_lower]

    # Keyword heuristics → 8 core types
    if any(kw in label_lower for kw in ['acid', 'ca', 'dca', 'lca', 'udca', 'gca', 'tca', 'oxo', 'mca', 'bile', 'amino']):
        return 'chemical'

    if any(kw in label_lower for kw in ['liver', 'serum', 'intestine', 'caecum', 'ileum', 'gallbladder',
                                         'gut', 'brain', 'tissue', 'cell', 'vein', 'artery', 'organ',
                                         'compartment', 'cell_type', 'cell_line']):
        return 'location'

    if any(kw in label_lower for kw in ['disease', 'disorder', 'syndrome', 'diabetes', 'obesity',
                                         'inflammation', 'cancer', 'carcinoma', 'pathology']):
        return 'disease'

    if any(kw in label_lower for kw in ['receptor', 'factor', 'protein', 'kinase', 'synthase',
                                         'reductase', 'nos', 'shp', 'fxr', 'tgr5', 'transporter',
                                         'enzyme']):
        return 'protein'

    if 'gene' in label_lower or 'genetic' in label_lower:
        return 'gene'

    if any(kw in label_lower for kw in ['pathway', 'signaling', 'signal']):
        return 'pathway'

    if any(kw in label_lower for kw in ['microbiota', 'microorganism', 'bacteria', 'microbe']):
        return 'microbiota'

    if any(kw in label_lower for kw in ['phenomenon', 'biological_context', 'effect', 'response', 'phenotype',
                                         'process', 'function', 'activity', 'mechanism',
                                         'procedure', 'treatment', 'therapy', 'intervention',
                                         'role', 'trait', 'characteristic']):
        return 'biological_context'

    return 'biological_context'


def normalize_relation_type(relation: str) -> str:
    """
    Normalize a relation type label.

    Args:
        relation: Raw relation type string

    Returns:
        Canonical relation type
    """
    if not relation:
        return 'associated_with'

    relation_lower = relation.lower().strip().rstrip('_')

    if relation_lower in [r.lower() for r in STANDARD_RELATION_TYPES]:
        for std_rel in STANDARD_RELATION_TYPES:
            if std_rel.lower() == relation_lower:
                return std_rel

    if relation_lower in RELATION_TYPE_MAPPING:
        return RELATION_TYPE_MAPPING[relation_lower]

    location_keywords = ['liver', 'intestine', 'serum', 'nafld', 'caecum', 'portal',
                         'vein', 'gut', 'brain', 'tissue', 'cell', 'organ', 'located',
                         'found', 'observed', 'expressed', 'detected']
    if any(kw in relation_lower for kw in location_keywords):
        return 'located_in'

    disease_keywords = ['disease', 'disorder', 'syndrome', 'diabetes', 'obesity', 'inflammation']
    if any(kw in relation_lower for kw in disease_keywords):
        return 'associated_with'

    if 'pathway' in relation_lower or 'path' in relation_lower:
        return 'involve_pathway'

    if any(kw in relation_lower for kw in ['inhibit', 'suppress', 'block', 'repress', 'down',
                                           'reduce', 'decrease', 'alleviate', 'ameliorate',
                                           'attenuate', 'mitigate']):
        return 'inhibits'

    if any(kw in relation_lower for kw in ['promote', 'enhance', 'increase', 'up', 'stimulate',
                                            'activate', 'induce', 'improve', 'restore']):
        return 'promotes'

    if any(kw in relation_lower for kw in ['modulate', 'regulate', 'control', 'affect', 'influence',
                                            'alter', 'mediate', 'reverse']):
        return 'modulates'

    if any(kw in relation_lower for kw in ['target', 'bind', 'interact', 'ligand', 'receptor']):
        return 'targets'

    if any(kw in relation_lower for kw in ['convert', 'transform', 'metabolize', 'produce', 'generate',
                                            'encode', 'catalyze', 'synthesize', 'derive']):
        return 'converts_to'

    if any(kw in relation_lower for kw in ['treat', 'prevent', 'protect', 'therapeutic']):
        return 'treats'

    if any(kw in relation_lower for kw in ['cause', 'trigger', 'lead', 'result']):
        return 'causes'

    return 'associated_with'


# ==================== Helpers ====================

def canonical_node_type(node_type: str) -> str:
    """Pipeline canonical node type (legacy phenomenon → biological_context)."""
    return normalize_node_type(node_type)


def node_type_lookup_keys(node_type: str) -> list[str]:
    """Lookup keys for entity dictionaries: canonical type + legacy aliases."""
    c = canonical_node_type(node_type)
    keys = [c]
    if c == "biological_context" and "phenomenon" not in keys:
        keys.append("phenomenon")
    return keys


def get_all_standard_node_types() -> Set[str]:
    """Return all standard node types."""
    return STANDARD_NODE_TYPES.copy()


def get_all_standard_relation_types() -> Set[str]:
    """Return all standard relation types."""
    return STANDARD_RELATION_TYPES.copy()


def is_standard_node_type(node_type: str) -> bool:
    """True if node_type is a standard node type."""
    return node_type.lower() in [t.lower() for t in STANDARD_NODE_TYPES]


def is_standard_relation_type(relation: str) -> bool:
    """True if relation is a standard relation type."""
    return relation.lower() in [r.lower() for r in STANDARD_RELATION_TYPES]


# ==================== Extraction prompts ====================

def get_standard_entity_types_for_extraction() -> Dict[str, str]:
    """
    Entity type definitions for the PDF extraction script.

    Returns:
        Dict mapping type name → description
    """
    return {
        "chemical": "Chemical/drug/metabolite/amino acid",
        "disease": "Disease/disorder/syndrome",
        "gene": "Gene target",
        "location": "Location/cell/tissue/organ/subcellular (including cell type and cell line)",
        "microbiota": "Microbiota/microbial community/genus",
        "pathway": "Pathway/signaling pathway",
        "protein": "Protein/enzyme/transporter/receptor/factor",
        "biological_context": (
            "Specific measurable biological effect, physiological response, or molecular/cellular event "
            "(e.g. apoptosis, cytokine secretion, glucose homeostasis, vasodilation). "
            "NOT for signaling pathways (use pathway), proteins/enzymes (use protein), "
            "diseases (use disease), chemicals (use chemical), or vague umbrella phrases."
        )
    }


def get_standard_relation_types_for_extraction() -> list:
    """
    Relation type list for the PDF extraction script.

    Returns:
        List of standard relation type names
    """
    return list(STANDARD_RELATION_TYPES)
