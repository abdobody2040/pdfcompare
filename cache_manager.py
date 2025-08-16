"""
Cache management module using Replit DB for storing OCR results and improving performance.
Implements intelligent caching strategies for multilingual PDF processing.
"""

import os
import json
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
import pickle
import base64

# Try to import Replit DB, fallback to local storage if not available
try:
    from replit import db
    REPLIT_DB_AVAILABLE = True
    print("Replit DB initialized successfully")
except ImportError:
    REPLIT_DB_AVAILABLE = False
    db = {}
    print("Replit DB not available, using local storage fallback")

class CacheManager:
    def __init__(self):
        """Initialize cache manager."""
        self.use_replit_db = REPLIT_DB_AVAILABLE
        self.cache_prefix = "pdf_ocr_cache"
        self.metadata_prefix = "pdf_metadata_cache"
        self.comparison_prefix = "pdf_comparison_cache"
        
        # Cache expiration settings (in hours)
        self.default_expiration = 24
        self.ocr_cache_expiration = 168  # 7 days
        self.comparison_cache_expiration = 72  # 3 days
        
        # Local fallback storage
        if not self.use_replit_db:
            self.local_cache = {}
    
    def generate_cache_key(self, pdf_hash: str, language: str, cache_type: str = "ocr") -> str:
        """
        Generate a unique cache key for PDF and language combination.
        """
        key_parts = [cache_type, pdf_hash, language]
        key_string = "_".join(key_parts)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def cache_ocr_results(self, pdf_hash: str, language: str, ocr_results: List[Dict]) -> bool:
        """
        Cache OCR results for a PDF.
        """
        try:
            cache_key = f"{self.cache_prefix}_{self.generate_cache_key(pdf_hash, language, 'ocr')}"
            
            cache_data = {
                'pdf_hash': pdf_hash,
                'language': language,
                'results': ocr_results,
                'cached_at': datetime.now().isoformat(),
                'expires_at': (datetime.now() + timedelta(hours=self.ocr_cache_expiration)).isoformat(),
                'result_count': len(ocr_results)
            }
            
            if self.use_replit_db:
                db[cache_key] = json.dumps(cache_data, ensure_ascii=False)
            else:
                self.local_cache[cache_key] = cache_data
            
            print(f"OCR results cached for {language} language, {len(ocr_results)} pages")
            return True
            
        except Exception as e:
            print(f"Failed to cache OCR results: {e}")
            return False
    
    def get_cached_ocr_results(self, pdf_hash: str, language: str) -> Optional[List[Dict]]:
        """
        Retrieve cached OCR results.
        """
        try:
            cache_key = f"{self.cache_prefix}_{self.generate_cache_key(pdf_hash, language, 'ocr')}"
            
            if self.use_replit_db:
                if cache_key in db:
                    cache_data = json.loads(db[cache_key])
                else:
                    return None
            else:
                cache_data = self.local_cache.get(cache_key)
            
            if not cache_data:
                return None
            
            # Check expiration
            if self._is_expired(cache_data.get('expires_at')):
                self._remove_cache_entry(cache_key)
                return None
            
            print(f"Retrieved cached OCR results: {cache_data.get('result_count', 0)} pages")
            return cache_data.get('results')
            
        except Exception as e:
            print(f"Failed to retrieve cached OCR results: {e}")
            return None
    
    def cache_pdf_metadata(self, pdf_hash: str, metadata: Dict) -> bool:
        """
        Cache PDF metadata.
        """
        try:
            cache_key = f"{self.metadata_prefix}_{pdf_hash}"
            
            cache_data = {
                'pdf_hash': pdf_hash,
                'metadata': metadata,
                'cached_at': datetime.now().isoformat(),
                'expires_at': (datetime.now() + timedelta(hours=self.default_expiration)).isoformat()
            }
            
            if self.use_replit_db:
                db[cache_key] = json.dumps(cache_data, ensure_ascii=False)
            else:
                self.local_cache[cache_key] = cache_data
            
            return True
            
        except Exception as e:
            print(f"Failed to cache PDF metadata: {e}")
            return False
    
    def get_cached_pdf_metadata(self, pdf_hash: str) -> Optional[Dict]:
        """
        Retrieve cached PDF metadata.
        """
        try:
            cache_key = f"{self.metadata_prefix}_{pdf_hash}"
            
            if self.use_replit_db:
                if cache_key in db:
                    cache_data = json.loads(db[cache_key])
                else:
                    return None
            else:
                cache_data = self.local_cache.get(cache_key)
            
            if not cache_data:
                return None
            
            # Check expiration
            if self._is_expired(cache_data.get('expires_at')):
                self._remove_cache_entry(cache_key)
                return None
            
            return cache_data.get('metadata')
            
        except Exception as e:
            print(f"Failed to retrieve cached PDF metadata: {e}")
            return None
    
    def cache_comparison_results(self, pdf1_hash: str, pdf2_hash: str, language: str, 
                               comparison_results: Dict) -> bool:
        """
        Cache comparison results between two PDFs.
        """
        try:
            # Create combined hash for comparison
            combined_hash = hashlib.md5(f"{pdf1_hash}_{pdf2_hash}_{language}".encode()).hexdigest()
            cache_key = f"{self.comparison_prefix}_{combined_hash}"
            
            cache_data = {
                'pdf1_hash': pdf1_hash,
                'pdf2_hash': pdf2_hash,
                'language': language,
                'results': comparison_results,
                'cached_at': datetime.now().isoformat(),
                'expires_at': (datetime.now() + timedelta(hours=self.comparison_cache_expiration)).isoformat()
            }
            
            if self.use_replit_db:
                db[cache_key] = json.dumps(cache_data, ensure_ascii=False)
            else:
                self.local_cache[cache_key] = cache_data
            
            print(f"Comparison results cached for {language} language")
            return True
            
        except Exception as e:
            print(f"Failed to cache comparison results: {e}")
            return False
    
    def get_cached_comparison_results(self, pdf1_hash: str, pdf2_hash: str, 
                                    language: str) -> Optional[Dict]:
        """
        Retrieve cached comparison results.
        """
        try:
            combined_hash = hashlib.md5(f"{pdf1_hash}_{pdf2_hash}_{language}".encode()).hexdigest()
            cache_key = f"{self.comparison_prefix}_{combined_hash}"
            
            if self.use_replit_db:
                if cache_key in db:
                    cache_data = json.loads(db[cache_key])
                else:
                    return None
            else:
                cache_data = self.local_cache.get(cache_key)
            
            if not cache_data:
                return None
            
            # Check expiration
            if self._is_expired(cache_data.get('expires_at')):
                self._remove_cache_entry(cache_key)
                return None
            
            print("Retrieved cached comparison results")
            return cache_data.get('results')
            
        except Exception as e:
            print(f"Failed to retrieve cached comparison results: {e}")
            return None
    
    def _is_expired(self, expires_at: str) -> bool:
        """
        Check if cache entry is expired.
        """
        try:
            if not expires_at:
                return True
            
            expiry_date = datetime.fromisoformat(expires_at)
            return datetime.now() > expiry_date
            
        except Exception:
            return True
    
    def _remove_cache_entry(self, cache_key: str):
        """
        Remove expired cache entry.
        """
        try:
            if self.use_replit_db:
                if cache_key in db:
                    del db[cache_key]
            else:
                if cache_key in self.local_cache:
                    del self.local_cache[cache_key]
        except Exception as e:
            print(f"Failed to remove cache entry: {e}")
    
    def clear_expired_cache(self) -> int:
        """
        Clear all expired cache entries.
        Returns number of entries cleared.
        """
        cleared_count = 0
        
        try:
            if self.use_replit_db:
                # Get all cache keys
                cache_keys = [key for key in db.keys() if 
                            key.startswith(self.cache_prefix) or 
                            key.startswith(self.metadata_prefix) or 
                            key.startswith(self.comparison_prefix)]
                
                for cache_key in cache_keys:
                    try:
                        cache_data = json.loads(db[cache_key])
                        if self._is_expired(cache_data.get('expires_at')):
                            del db[cache_key]
                            cleared_count += 1
                    except Exception:
                        # Remove corrupted entries
                        del db[cache_key]
                        cleared_count += 1
            
            else:
                # Local cache cleanup
                keys_to_remove = []
                for cache_key, cache_data in self.local_cache.items():
                    if (cache_key.startswith(self.cache_prefix) or 
                        cache_key.startswith(self.metadata_prefix) or 
                        cache_key.startswith(self.comparison_prefix)):
                        
                        if self._is_expired(cache_data.get('expires_at')):
                            keys_to_remove.append(cache_key)
                
                for key in keys_to_remove:
                    del self.local_cache[key]
                    cleared_count += 1
            
            print(f"Cleared {cleared_count} expired cache entries")
            return cleared_count
            
        except Exception as e:
            print(f"Failed to clear expired cache: {e}")
            return 0
    
    def get_cache_statistics(self) -> Dict:
        """
        Get cache usage statistics.
        """
        try:
            stats = {
                'total_entries': 0,
                'ocr_cache_entries': 0,
                'metadata_cache_entries': 0,
                'comparison_cache_entries': 0,
                'total_size_mb': 0,
                'oldest_entry': None,
                'newest_entry': None
            }
            
            if self.use_replit_db:
                all_keys = list(db.keys())
            else:
                all_keys = list(self.local_cache.keys())
            
            cache_keys = [key for key in all_keys if 
                         key.startswith(self.cache_prefix) or 
                         key.startswith(self.metadata_prefix) or 
                         key.startswith(self.comparison_prefix)]
            
            stats['total_entries'] = len(cache_keys)
            
            # Count by type
            for key in cache_keys:
                if key.startswith(self.cache_prefix):
                    stats['ocr_cache_entries'] += 1
                elif key.startswith(self.metadata_prefix):
                    stats['metadata_cache_entries'] += 1
                elif key.startswith(self.comparison_prefix):
                    stats['comparison_cache_entries'] += 1
            
            # Calculate approximate size and dates
            dates = []
            total_size = 0
            
            for key in cache_keys:
                try:
                    if self.use_replit_db:
                        data = json.loads(db[key])
                        size = len(db[key].encode('utf-8'))
                    else:
                        data = self.local_cache[key]
                        size = len(str(data).encode('utf-8'))
                    
                    total_size += size
                    
                    if 'cached_at' in data:
                        dates.append(data['cached_at'])
                
                except Exception:
                    continue
            
            stats['total_size_mb'] = round(total_size / (1024 * 1024), 2)
            
            if dates:
                dates.sort()
                stats['oldest_entry'] = dates[0]
                stats['newest_entry'] = dates[-1]
            
            return stats
            
        except Exception as e:
            print(f"Failed to get cache statistics: {e}")
            return {'error': str(e)}
    
    def clear_all_cache(self) -> bool:
        """
        Clear all cache entries.
        """
        try:
            if self.use_replit_db:
                cache_keys = [key for key in db.keys() if 
                            key.startswith(self.cache_prefix) or 
                            key.startswith(self.metadata_prefix) or 
                            key.startswith(self.comparison_prefix)]
                
                for key in cache_keys:
                    del db[key]
            
            else:
                keys_to_remove = []
                for key in self.local_cache.keys():
                    if (key.startswith(self.cache_prefix) or 
                        key.startswith(self.metadata_prefix) or 
                        key.startswith(self.comparison_prefix)):
                        keys_to_remove.append(key)
                
                for key in keys_to_remove:
                    del self.local_cache[key]
            
            print("All cache entries cleared")
            return True
            
        except Exception as e:
            print(f"Failed to clear all cache: {e}")
            return False

# Global instance
cache_manager = CacheManager()
