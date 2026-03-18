from abc import ABC, abstractmethod

class NewsStorage(ABC):
    @abstractmethod
    def save_to_buffer(self, news_items):
        """Save raw news metadata to the 7-day rolling buffer"""
        pass
        
    @abstractmethod
    def get_buffer_items(self, days=7):
        """Retrieve items from the rolling buffer"""
        pass
        
    @abstractmethod
    def save_briefing(self, content, briefing_type="daily"):
        """Save a processed briefing to the permanent archive"""
        pass
        
    @abstractmethod
    def save_sent_link(self, url):
        """Record a link as 'sent' to prevent duplicates"""
        pass
        
    @abstractmethod
    def is_link_sent(self, url, days=7):
        """Check if a link was sent in the last N days"""
        pass
        
    @abstractmethod
    def save_event_key(self, key_phrase):
        """Save a semantic event key for cross-day deduplication"""
        pass
        
    @abstractmethod
    def get_recent_event_keys(self, days=3):
        """Retrieve event keys from the last N days"""
        pass
        
    @abstractmethod
    def purge_old_data(self):
        """Auto-purge buffer and sent links older than configured retention"""
        pass
