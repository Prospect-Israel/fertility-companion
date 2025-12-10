import json
import os
from datetime import datetime, timedelta
import statistics

class FertilityTracker:
    def __init__(self, user_id):
        self.user_id = user_id
        self.data_file = f'data/{user_id}.json'
        self.profile = self.load_data()
    
    def load_data(self):
        try:
            with open(self.data_file, 'r') as f:
                data = json.load(f)
                # Ensure all required keys exist
                return self.ensure_profile_structure(data)
        except FileNotFoundError:
            return self.create_default_profile()
    
    def create_default_profile(self):
        """Create a new user profile with all required fields"""
        return {
            'user_info': {
                'name': '',
                'age': None,
                'height_cm': None,
                'weight_kg': None,
                'medical_conditions': [],
                'contraception_history': [],
                'pregnancy_history': [],
                'cycle_length': 28,
                'period_length': 5
            },
            'cycles': [],
            'symptoms_log': [],
            'bbt_data': [],
            'ovulation_tests': [],
            'medications': [],
            'appointments': [],
            'notes': []
        }
    
    def ensure_profile_structure(self, data):
        """Ensure the profile has all required keys"""
        default_profile = self.create_default_profile()
        
        # Merge existing data with default structure
        if 'user_info' not in data:
            data['user_info'] = default_profile['user_info']
        else:
            # Ensure all user_info fields exist
            for key in default_profile['user_info']:
                if key not in data['user_info']:
                    data['user_info'][key] = default_profile['user_info'][key]
        
        # Ensure all main keys exist
        for key in default_profile:
            if key not in data:
                data[key] = default_profile[key]
        
        return data
    
    def save_data(self):
        with open(self.data_file, 'w') as f:
            json.dump(self.profile, f, indent=2)
    
    def record_period(self, start_date, end_date, symptoms=None, flow_level='medium'):
        cycle_data = {
            'period_start': start_date,
            'period_end': end_date,
            'symptoms': symptoms or [],
            'flow_level': flow_level,
            'logged_date': datetime.now().isoformat()
        }
        
        # Calculate cycle length if we have previous data
        if self.profile['cycles']:
            last_cycle = self.profile['cycles'][-1]
            last_start = datetime.strptime(last_cycle['period_start'], '%Y-%m-%d')
            current_start = datetime.strptime(start_date, '%Y-%m-%d')
            cycle_length = (current_start - last_start).days
            cycle_data['cycle_length'] = cycle_length
        
        self.profile['cycles'].append(cycle_data)
        self.save_data()
    
    def record_symptoms(self, symptom_data):
        symptom_data['date'] = datetime.now().isoformat()
        self.profile['symptoms_log'].append(symptom_data)
        self.save_data()
    
    def record_bbt(self, temperature, date=None):
        bbt_data = {
            'date': date or datetime.now().isoformat(),
            'temperature': temperature,
            'time': datetime.now().strftime('%H:%M')
        }
        self.profile['bbt_data'].append(bbt_data)
        self.save_data()
    
    def calculate_fertile_window(self):
        # Safe check for cycles
        if not self.profile.get('cycles'):
            return None
        
        if len(self.profile['cycles']) == 0:
            return None
        
        avg_cycle = self.calculate_average_cycle()
        last_start = datetime.strptime(self.profile['cycles'][-1]['period_start'], '%Y-%m-%d')
        
        ovulation_day = avg_cycle - 14
        fertile_start = last_start + timedelta(days=ovulation_day - 5)
        fertile_end = last_start + timedelta(days=ovulation_day + 1)
        
        return {
            'fertile_start': fertile_start.strftime('%Y-%m-%d'),
            'fertile_end': fertile_end.strftime('%Y-%m-%d'),
            'ovulation_day': (last_start + timedelta(days=ovulation_day)).strftime('%Y-%m-%d'),
            'next_period': (last_start + timedelta(days=avg_cycle)).strftime('%Y-%m-%d'),
            'current_cycle_day': (datetime.now() - last_start).days + 1
        }
    
    def calculate_average_cycle(self):
        # Safe check for cycles
        if not self.profile.get('cycles'):
            return self.profile['user_info'].get('cycle_length', 28)
        
        if len(self.profile['cycles']) < 2:
            return self.profile['user_info'].get('cycle_length', 28)
        
        cycle_lengths = []
        for i in range(1, len(self.profile['cycles'])):
            prev_start = datetime.strptime(self.profile['cycles'][i-1]['period_start'], '%Y-%m-%d')
            curr_start = datetime.strptime(self.profile['cycles'][i]['period_start'], '%Y-%m-%d')
            length = (curr_start - prev_start).days
            cycle_lengths.append(length)
        
        return statistics.mean(cycle_lengths)
    
    def get_dashboard_data(self):
        # Safe data access
        fertile_data = self.calculate_fertile_window()
        current_phase = "Unknown"
        current_day = 0
        
        if fertile_data:
            current_day = fertile_data.get('current_cycle_day', 0)
            if current_day <= 7:
                current_phase = "Menstrual"
            elif current_day <= 14:
                current_phase = "Follicular"
            elif current_day <= 21:
                current_phase = "Ovulatory"
            else:
                current_phase = "Luteal"
        
        return {
            'username': self.profile['user_info'].get('name', 'User'),
            'cycle_count': len(self.profile.get('cycles', [])),
            'symptom_count': len(self.profile.get('symptoms_log', [])),
            'current_phase': current_phase,
            'current_day': current_day,
            'fertile_data': fertile_data,
            'recent_cycles': self.profile.get('cycles', [])[-3:],  # Last 3 cycles
            'recent_symptoms': self.profile.get('symptoms_log', [])[-5:]  # Last 5 symptoms
        }
    
    def get_health_insights(self):
        insights = []
        
        cycles = self.profile.get('cycles', [])
        if len(cycles) >= 3:
            avg_cycle = self.calculate_average_cycle()
            if 21 <= avg_cycle <= 35:
                insights.append("Your cycle length is within normal range")
            else:
                insights.append("Your cycle length may need medical attention")
        
        # Add more insight logic here
        if len(cycles) == 0:
            insights.append("Start tracking your cycles to get personalized insights!")
        
        return insights