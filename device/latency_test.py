import time
import statistics
from device.utils.db_manager import DatabaseManager

class LatencyTester:
    def __init__(self):
        self.db = DatabaseManager()
    
    def measure_local_inference(self, func):
        """
        Measure latency of local inference
        Returns: duration in milliseconds
        """
        start_time = time.time()
        result = func()
        end_time = time.time()
        
        duration_ms = (end_time - start_time) * 1000
        
        # Log to database
        self.db.log_latency('local', duration_ms)
        
        return duration_ms, result
    
    def simulate_cloud_inference(self, image_size_kb=100):
        """
        Simulate cloud-based inference latency
        Includes: upload time + processing + download time
        Returns: duration in milliseconds
        """
        start_time = time.time()
        
        # Simulate network upload (assume 1 Mbps upload speed)
        upload_time = (image_size_kb * 8) / 1000  # seconds
        time.sleep(upload_time)
        
        # Simulate cloud processing (typically 100-300ms)
        processing_time = 0.15
        time.sleep(processing_time)
        
        # Simulate network download (small response, ~10KB)
        download_time = (10 * 8) / 1000
        time.sleep(download_time)
        
        end_time = time.time()
        duration_ms = (end_time - start_time) * 1000
        
        # Log to database
        self.db.log_latency('cloud', duration_ms)
        
        return duration_ms
    
    def get_statistics(self, limit=100):
        """
        Get latency statistics for comparison
        Returns: dict with local and cloud stats
        """
        logs = self.db.get_latency_stats(limit)
        
        local_times = [log[1] for log in logs if log[0] == 'local']
        cloud_times = [log[1] for log in logs if log[0] == 'cloud']
        
        stats = {
            'local': self._calculate_stats(local_times),
            'cloud': self._calculate_stats(cloud_times)
        }
        
        if stats['local']['mean'] and stats['cloud']['mean']:
            stats['speedup'] = stats['cloud']['mean'] / stats['local']['mean']
        else:
            stats['speedup'] = 0
        
        return stats
    
    def _calculate_stats(self, times):
        """Calculate statistical metrics"""
        if not times:
            return {
                'mean': 0,
                'median': 0,
                'min': 0,
                'max': 0,
                'count': 0
            }
        
        return {
            'mean': statistics.mean(times),
            'median': statistics.median(times),
            'min': min(times),
            'max': max(times),
            'count': len(times)
        }
    
    def get_recent_logs(self, limit=50):
        """Get recent latency logs for charting"""
        logs = self.db.get_latency_stats(limit)
        
        formatted = []
        for log in logs:
            formatted.append({
                'type': log[0],
                'duration': log[1],
                'timestamp': log[2]
            })
        
        return formatted

# Global latency tester
latency_tester = LatencyTester()
