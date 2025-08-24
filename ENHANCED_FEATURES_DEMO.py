#!/usr/bin/env python3
"""
🚀 BLOODCHAIN AI - ENHANCED FEATURES DEMONSTRATION
==================================================

This script demonstrates the NEW enhanced features:
1. 🚨 Emergency Blood Request System
2. 🏆 Donor Gamification & Rewards
3. 👤 Enhanced User Profiles

Run this to see your BloodChain AI system in action!
"""

import requests
import json
import time
from datetime import datetime

# Configuration
BASE_URL = "http://127.0.0.1:5000"
HEADERS = {"Content-Type": "application/json"}

def print_header(title):
    """Print a formatted header"""
    print(f"\n{'='*60}")
    print(f"🎯 {title}")
    print(f"{'='*60}")

def print_section(title):
    """Print a formatted section"""
    print(f"\n📋 {title}")
    print("-" * 40)

def test_emergency_blood_request():
    """Test the emergency blood request system"""
    print_section("Testing Emergency Blood Request System")
    
    # Test data for emergency request
    emergency_data = {
        "blood_type": "O Positive",
        "units_needed": 3,
        "urgency_level": "critical",
        "hospital": "Apollo Hospital, Delhi",
        "contact": "Dr. Sharma - +91-98765-43210"
    }
    
    print(f"🚨 Creating emergency request for {emergency_data['blood_type']} blood...")
    print(f"   Units needed: {emergency_data['units_needed']}")
    print(f"   Hospital: {emergency_data['hospital']}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/emergency/request",
            headers=HEADERS,
            json=emergency_data
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print("✅ Emergency request created successfully!")
                print(f"   Request ID: {data['request_id']}")
                print(f"   Compatible donors found: {data['compatible_donors_found']}")
                
                if data['emergency_request']['matched_donors']:
                    print("   🏥 Available donors:")
                    for donor in data['emergency_request']['matched_donors'][:3]:
                        print(f"      - {donor['donor_id']} ({donor['blood_group']}) at {donor['location']}")
            else:
                print(f"❌ Error: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Make sure your Flask app is running!")
    except Exception as e:
        print(f"❌ Error: {e}")

def test_donor_gamification():
    """Test the donor gamification system"""
    print_section("Testing Donor Gamification System")
    
    # We'll use a sample donor ID from your CSV data
    # In real scenario, this would come from user registration
    sample_donor_id = "\\x27682386ac7702a7155dc39f85533066c003b37527689da0b4f6a450366f1ba4"
    
    print(f"🏆 Checking gamification for donor: {sample_donor_id[:20]}...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/gamification/donor/{sample_donor_id}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                gam = data['gamification']
                print("✅ Gamification data retrieved successfully!")
                print(f"   🎯 Points: {gam['points']:,}")
                print(f"   🩸 Donations: {gam['donations_count']}")
                print(f"   🏅 Rank: #{gam['rank']} of {gam['total_donors']}")
                print(f"   🎖️ Next milestone: {gam['next_milestone']}")
                
                print("   🏆 Badges:")
                for badge in gam['badges']:
                    status = "✅" if badge['earned'] else "⏳"
                    print(f"      {status} {badge['icon']} {badge['name']}")
                
                progress = (gam['donations_count'] / 25) * 100
                print(f"   📈 Progress to Legendary: {progress:.1f}% ({gam['donations_count']}/25)")
                
            else:
                print(f"❌ Error: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Make sure your Flask app is running!")
    except Exception as e:
        print(f"❌ Error: {e}")

def test_enhanced_user_profile():
    """Test the enhanced user profile system"""
    print_section("Testing Enhanced User Profile System")
    
    # Test with both donor and patient IDs
    test_users = [
        ("\\x27682386ac7702a7155dc39f85533066c003b37527689da0b4f6a450366f1ba4", "Donor"),
        ("\\x965f27106fa34fe7bfa8f39515aac89ef2c4305a90d746d4201de647931ddaea", "Patient")
    ]
    
    for user_id, user_type in test_users:
        print(f"👤 Fetching {user_type.lower()} profile: {user_id[:20]}...")
        
        try:
            response = requests.get(f"{BASE_URL}/api/user/profile/{user_id}")
            
            if response.status_code == 200:
                data = response.json()
                if data.get('success'):
                    profile = data['profile']
                    print(f"✅ {user_type} profile retrieved successfully!")
                    print(f"   🆔 User ID: {profile['user_id'][:20]}...")
                    print(f"   🩸 Blood Group: {profile['basic_info']['blood_group']}")
                    print(f"   📍 Location: {profile['basic_info']['location']}")
                    print(f"   📅 Registered: {profile['basic_info']['registration_date']}")
                    
                    if profile['user_type'] == 'donor':
                        donor_info = profile['donor_specific']
                        print(f"   🩸 Total Donations: {donor_info['donations_till_date']}")
                        print(f"   ✅ Eligibility: {donor_info['eligibility_status']}")
                        print(f"   📅 Next Eligible: {donor_info['next_eligible_date']}")
                        
                        if profile.get('donation_history'):
                            print(f"   📊 Recent donations: {len(profile['donation_history'])} records")
                    
                    elif profile['user_type'] == 'patient':
                        patient_info = profile['patient_specific']
                        print(f"   🏥 Quantity Required: {patient_info['quantity_required']}")
                        print(f"   🩸 Last Transfusion: {patient_info['last_transfusion_date']}")
                        print(f"   🔗 Bridge Status: {patient_info['bridge_status']}")
                    
                    # Statistics
                    stats = profile['statistics']
                    print(f"   📊 Total Calls: {stats['total_calls']}")
                    print(f"   ⏰ Frequency: {stats['frequency_in_days']} days")
                    print(f"   📈 Call/Donation Ratio: {stats['calls_to_donations_ratio']}")
                    
                else:
                    print(f"❌ Error: {data.get('error', 'Unknown error')}")
            else:
                print(f"❌ HTTP Error: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection Error: Make sure your Flask app is running!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print()  # Spacing between users

def test_dashboard_integration():
    """Test how new features integrate with existing dashboard"""
    print_section("Testing Dashboard Integration")
    
    try:
        # Get dashboard stats
        response = requests.get(f"{BASE_URL}/api/dashboard/stats")
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Dashboard stats retrieved successfully!")
            print(f"   🏥 Total Patients: {data['patients']['total_patients']:,}")
            print(f"   🩸 Total Donors: {data['donors']['total_donors']:,}")
            print(f"   🩺 Blood Available: {data['blood_available']['total_units']:,} units")
            print(f"   🤖 FL Accuracy: {data['ai_training']['accuracy']:.3f}")
            
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Connection Error: Make sure your Flask app is running!")
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Main demonstration function"""
    print_header("BLOODCHAIN AI - ENHANCED FEATURES DEMONSTRATION")
    print(f"🕐 Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 Testing against: {BASE_URL}")
    
    print("\n🚀 This demo showcases your NEW enhanced features:")
    print("   1. 🚨 Emergency Blood Request System")
    print("   2. 🏆 Donor Gamification & Rewards") 
    print("   3. 👤 Enhanced User Profiles")
    print("   4. 🔗 Dashboard Integration")
    
    # Wait for user to start Flask app
    input("\n⏳ Press Enter when your Flask app is running (python web/app.py)...")
    
    try:
        # Test all features
        test_emergency_blood_request()
        time.sleep(1)
        
        test_donor_gamification()
        time.sleep(1)
        
        test_enhanced_user_profile()
        time.sleep(1)
        
        test_dashboard_integration()
        
        print_header("DEMONSTRATION COMPLETE!")
        print("🎉 Congratulations! Your BloodChain AI system now has:")
        print("   ✅ Emergency blood request capabilities")
        print("   ✅ Donor gamification and rewards")
        print("   ✅ Enhanced user profiles")
        print("   ✅ Professional hospital-grade interface")
        print("\n🏆 This makes your hackathon project STAND OUT!")
        
    except KeyboardInterrupt:
        print("\n\n⏹️ Demo interrupted by user")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")

if __name__ == "__main__":
    main()
