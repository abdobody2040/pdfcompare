"""
Text comparison engine for highlighting differences between PDF documents.
Supports multilingual text comparison with RTL and complex script handling.
"""

import difflib
from typing import List, Dict, Tuple, Optional
import re
import html
from language_config import is_rtl_language

class ComparisonEngine:
    def __init__(self):
        """Initialize comparison engine."""
        self.differ = difflib.unified_diff
    
    def compare_documents(self, doc1_pages: List[Dict], doc2_pages: List[Dict]) -> Dict:
        """
        Compare two documents page by page.
        Returns detailed comparison results.
        """
        try:
            results = {
                'total_pages_doc1': len(doc1_pages),
                'total_pages_doc2': len(doc2_pages),
                'page_comparisons': [],
                'summary': {
                    'total_differences': 0,
                    'added_text': 0,
                    'deleted_text': 0,
                    'modified_text': 0,
                    'identical_pages': 0
                }
            }
            
            max_pages = max(len(doc1_pages), len(doc2_pages))
            
            for page_num in range(1, max_pages + 1):
                # Get page data
                doc1_page = next((p for p in doc1_pages if p['page'] == page_num), None)
                doc2_page = next((p for p in doc2_pages if p['page'] == page_num), None)
                
                doc1_text = doc1_page['text'] if doc1_page else ""
                doc2_text = doc2_page['text'] if doc2_page else ""
                
                # Determine language for proper handling
                language = self._detect_page_language(doc1_page, doc2_page)
                
                # Compare page texts
                page_comparison = self._compare_page_texts(
                    doc1_text, doc2_text, page_num, language
                )
                
                results['page_comparisons'].append(page_comparison)
                
                # Update summary
                self._update_summary(results['summary'], page_comparison)
            
            return results
            
        except Exception as e:
            print(f"Document comparison failed: {e}")
            return {'error': str(e)}
    
    def _detect_page_language(self, doc1_page: Optional[Dict], doc2_page: Optional[Dict]) -> str:
        """Detect the primary language of the page."""
        # Use language from the page with more content
        if doc1_page and doc2_page:
            if doc1_page.get('word_count', 0) >= doc2_page.get('word_count', 0):
                return doc1_page.get('language', 'en')
            else:
                return doc2_page.get('language', 'en')
        elif doc1_page:
            return doc1_page.get('language', 'en')
        elif doc2_page:
            return doc2_page.get('language', 'en')
        else:
            return 'en'
    
    def _compare_page_texts(self, text1: str, text2: str, page_num: int, language: str) -> Dict:
        """
        Compare texts of a single page.
        """
        try:
            # Normalize texts for comparison
            normalized_text1 = self._normalize_text(text1, language)
            normalized_text2 = self._normalize_text(text2, language)
            
            # Generate line-by-line diff
            diff = list(difflib.unified_diff(
                normalized_text1.splitlines(keepends=True),
                normalized_text2.splitlines(keepends=True),
                fromfile=f'Document 1 - Page {page_num}',
                tofile=f'Document 2 - Page {page_num}',
                lineterm=''
            ))
            
            # Analyze differences
            differences = self._analyze_differences(diff)
            
            # Generate HTML comparison
            html_comparison = self._generate_html_comparison(
                normalized_text1, normalized_text2, language
            )
            
            # Calculate similarity ratio
            similarity = difflib.SequenceMatcher(
                None, normalized_text1, normalized_text2
            ).ratio()
            
            return {
                'page': page_num,
                'language': language,
                'similarity_ratio': similarity,
                'differences': differences,
                'diff_lines': diff,
                'html_comparison': html_comparison,
                'has_changes': len(differences['added']) > 0 or 
                              len(differences['deleted']) > 0 or 
                              len(differences['modified']) > 0,
                'text1_length': len(text1),
                'text2_length': len(text2),
                'is_rtl': is_rtl_language(language)
            }
            
        except Exception as e:
            print(f"Page text comparison failed: {e}")
            return {
                'page': page_num,
                'error': str(e),
                'has_changes': False,
                'similarity_ratio': 0.0
            }
    
    def _normalize_text(self, text: str, language: str) -> str:
        """
        Normalize text for better comparison.
        """
        if not text:
            return ""
        
        # Basic normalization
        text = text.strip()
        
        # Language-specific normalization
        if language == 'ar':
            text = self._normalize_arabic_text(text)
        elif language == 'hi':
            text = self._normalize_hindi_text(text)
        elif language in ['zh', 'ja', 'ko']:
            text = self._normalize_cjk_text(text)
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        return text
    
    def _normalize_arabic_text(self, text: str) -> str:
        """Normalize Arabic text for comparison."""
        import unicodedata
        
        # Normalize Unicode
        text = unicodedata.normalize('NFKC', text)
        
        # Remove or normalize diacritics
        arabic_diacritics = r'[\u064B-\u065F\u0670\u0640]'
        text = re.sub(arabic_diacritics, '', text)
        
        # Normalize similar characters
        replacements = {
            'ی': 'ي',  # Persian yeh to Arabic yeh
            'ک': 'ك',  # Persian kaf to Arabic kaf
            'ة': 'ه',  # Teh marbuta to heh
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        return text
    
    def _normalize_hindi_text(self, text: str) -> str:
        """Normalize Hindi text for comparison."""
        import unicodedata
        
        # Normalize Unicode
        text = unicodedata.normalize('NFKC', text)
        
        # Remove zero-width characters
        text = text.replace('\u200C', '')  # Zero-width non-joiner
        text = text.replace('\u200D', '')  # Zero-width joiner
        
        return text
    
    def _normalize_cjk_text(self, text: str) -> str:
        """Normalize CJK text for comparison."""
        import unicodedata
        
        # Normalize Unicode
        text = unicodedata.normalize('NFKC', text)
        
        # Remove spaces between CJK characters
        text = re.sub(r'(?<=[\u4e00-\u9fff])\s+(?=[\u4e00-\u9fff])', '', text)
        text = re.sub(r'(?<=[\u3040-\u309f])\s+(?=[\u3040-\u309f])', '', text)
        text = re.sub(r'(?<=[\u30a0-\u30ff])\s+(?=[\u30a0-\u30ff])', '', text)
        
        return text
    
    def _analyze_differences(self, diff_lines: List[str]) -> Dict:
        """
        Analyze diff output to categorize changes.
        """
        differences = {
            'added': [],
            'deleted': [],
            'modified': [],
            'context': []
        }
        
        current_context = []
        
        for line in diff_lines:
            if line.startswith('+++') or line.startswith('---') or line.startswith('@@'):
                continue
            elif line.startswith('+'):
                differences['added'].append(line[1:].strip())
            elif line.startswith('-'):
                differences['deleted'].append(line[1:].strip())
            else:
                differences['context'].append(line.strip())
        
        # Group adjacent additions and deletions as modifications
        i = 0
        while i < len(differences['added']) and i < len(differences['deleted']):
            if differences['added'][i] and differences['deleted'][i]:
                differences['modified'].append({
                    'old': differences['deleted'][i],
                    'new': differences['added'][i]
                })
                i += 1
            else:
                break
        
        # Remove processed items
        differences['added'] = differences['added'][i:]
        differences['deleted'] = differences['deleted'][i:]
        
        return differences
    
    def _generate_html_comparison(self, text1: str, text2: str, language: str) -> str:
        """
        Generate HTML comparison with highlighted differences.
        """
        try:
            # Use difflib HtmlDiff for side-by-side comparison
            html_diff = difflib.HtmlDiff(wrapcolumn=60)
            
            # Determine text direction
            text_direction = 'rtl' if is_rtl_language(language) else 'ltr'
            
            # Generate HTML
            html = html_diff.make_table(
                text1.splitlines(),
                text2.splitlines(),
                fromdesc='Document 1',
                todesc='Document 2',
                context=True,
                numlines=2
            )
            
            # Add RTL support and language-specific styling
            html = self._enhance_html_for_language(html, language, text_direction)
            
            return html
            
        except Exception as e:
            print(f"HTML generation failed: {e}")
            return f"<div>Error generating comparison: {str(e)}</div>"
    
    def _enhance_html_for_language(self, html: str, language: str, direction: str) -> str:
        """
        Enhance HTML with language-specific styling.
        """
        # Add CSS for language support
        css = f"""
        <style>
        .diff_header {{
            background-color: #f0f0f0;
            font-weight: bold;
            text-align: center;
            direction: {direction};
        }}
        .diff_next {{
            background-color: #c0c0c0;
            text-align: center;
        }}
        .diff_add {{
            background-color: #aaffaa;
            direction: {direction};
        }}
        .diff_chg {{
            background-color: #ffff77;
            direction: {direction};
        }}
        .diff_sub {{
            background-color: #ffaaaa;
            direction: {direction};
        }}
        td {{
            font-family: {self._get_font_family(language)};
            font-size: 14px;
            direction: {direction};
            unicode-bidi: embed;
        }}
        table {{
            border-collapse: collapse;
            width: 100%;
        }}
        </style>
        """
        
        # Insert CSS at the beginning of HTML
        if '<table' in html:
            html = css + html
        
        return html
    
    def _get_font_family(self, language: str) -> str:
        """Get appropriate font family for language."""
        font_families = {
            'ar': '"Noto Sans Arabic", "Arial Unicode MS", serif',
            'fa': '"Noto Sans Arabic", "Arial Unicode MS", serif',
            'he': '"Noto Sans Hebrew", "Arial Unicode MS", serif',
            'ur': '"Noto Nastaliq Urdu", "Arial Unicode MS", serif',
            'hi': '"Noto Sans Devanagari", "Arial Unicode MS", serif',
            'bn': '"Noto Sans Bengali", "Arial Unicode MS", serif',
            'ta': '"Noto Sans Tamil", "Arial Unicode MS", serif',
            'te': '"Noto Sans Telugu", "Arial Unicode MS", serif',
            'zh': '"Noto Sans CJK SC", "SimSun", "Arial Unicode MS", serif',
            'ja': '"Noto Sans CJK JP", "Yu Gothic", "Arial Unicode MS", serif',
            'ko': '"Noto Sans CJK KR", "Malgun Gothic", "Arial Unicode MS", serif',
            'th': '"Noto Sans Thai", "Arial Unicode MS", serif',
        }
        
        return font_families.get(language, '"Noto Sans", "Arial", sans-serif')
    
    def _update_summary(self, summary: Dict, page_comparison: Dict):
        """Update comparison summary with page results."""
        if page_comparison.get('has_changes', False):
            differences = page_comparison.get('differences', {})
            summary['total_differences'] += len(differences.get('added', [])) + \
                                         len(differences.get('deleted', [])) + \
                                         len(differences.get('modified', []))
            summary['added_text'] += len(differences.get('added', []))
            summary['deleted_text'] += len(differences.get('deleted', []))
            summary['modified_text'] += len(differences.get('modified', []))
        else:
            summary['identical_pages'] += 1
    
    def export_comparison_results(self, comparison_results: Dict, format: str = 'html') -> str:
        """
        Export comparison results in specified format.
        """
        try:
            if format == 'html':
                return self._export_to_html(comparison_results)
            elif format == 'text':
                return self._export_to_text(comparison_results)
            elif format == 'json':
                import json
                return json.dumps(comparison_results, indent=2, ensure_ascii=False)
            else:
                raise ValueError(f"Unsupported export format: {format}")
                
        except Exception as e:
            print(f"Export failed: {e}")
            return f"Export error: {str(e)}"
    
    def _export_to_html(self, results: Dict) -> str:
        """Export results to HTML format."""
        html_parts = [
            "<html><head><title>PDF Comparison Results</title>",
            "<meta charset='utf-8'>",
            "<style>body{font-family:Arial,sans-serif;margin:20px;}</style>",
            "</head><body>",
            f"<h1>PDF Comparison Results</h1>",
            f"<h2>Summary</h2>",
            f"<p>Total differences: {results['summary']['total_differences']}</p>",
            f"<p>Identical pages: {results['summary']['identical_pages']}</p>",
            "<h2>Page-by-Page Comparison</h2>"
        ]
        
        for page_comp in results['page_comparisons']:
            if page_comp.get('has_changes', False):
                html_parts.append(f"<h3>Page {page_comp['page']}</h3>")
                html_parts.append(page_comp.get('html_comparison', ''))
        
        html_parts.append("</body></html>")
        return '\n'.join(html_parts)
    
    def _export_to_text(self, results: Dict) -> str:
        """Export results to plain text format."""
        text_parts = [
            "PDF COMPARISON RESULTS",
            "=" * 25,
            "",
            "SUMMARY:",
            f"Total differences: {results['summary']['total_differences']}",
            f"Identical pages: {results['summary']['identical_pages']}",
            "",
            "PAGE-BY-PAGE COMPARISON:",
            "-" * 25
        ]
        
        for page_comp in results['page_comparisons']:
            if page_comp.get('has_changes', False):
                text_parts.extend([
                    f"\nPage {page_comp['page']}:",
                    f"Similarity: {page_comp.get('similarity_ratio', 0):.2%}",
                    "Differences:"
                ])
                
                for diff_line in page_comp.get('diff_lines', []):
                    text_parts.append(f"  {diff_line}")
        
        return '\n'.join(text_parts)

# Global instance
comparison_engine = ComparisonEngine()
