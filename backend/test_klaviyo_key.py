"""
Simple Klaviyo API Key Test Script
Run this to verify your API key works before using the full app.
"""
import httpx
import sys

def test_klaviyo_key(api_key):
    """Test if a Klaviyo API key is valid and has proper permissions"""
    
    print("=" * 60)
    print("KLAVIYO API KEY TEST")
    print("=" * 60)
    
    # Check key format
    print("\n1. Checking key format...")
    if not api_key.startswith("pk_"):
        print("   ❌ ERROR: Key must start with 'pk_' (private key)")
        print("   Your key starts with:", api_key[:10])
        return False
    if api_key.startswith("pk_public"):
        print("   ❌ ERROR: This is a PUBLIC key, you need a PRIVATE key")
        print("   Public keys start with 'pk_public'")
        print("   Private keys start with 'pk_' (without 'public')")
        return False
    print("   ✅ Key format looks correct")
    
    # Test authentication
    print("\n2. Testing authentication...")
    headers = {
        "Authorization": f"Klaviyo-API-Key {api_key}",
        "revision": "2024-07-15",
        "Accept": "application/json"
    }
    
    try:
        response = httpx.get(
            "https://a.klaviyo.com/api/accounts/",
            headers=headers,
            timeout=10.0
        )
        
        if response.status_code == 200:
            print("   ✅ Authentication successful!")
            account_data = response.json()
            if "data" in account_data:
                account_name = account_data["data"][0].get("attributes", {}).get("contact_information", {}).get("organization_name", "Unknown")
                print(f"   📧 Account: {account_name}")
        elif response.status_code == 401:
            print("   ❌ ERROR: Invalid API key (401 Unauthorized)")
            print("   The key is not recognized by Klaviyo")
            return False
        elif response.status_code == 403:
            print("   ❌ ERROR: Permission denied (403 Forbidden)")
            print("   The key doesn't have necessary permissions")
            return False
        else:
            print(f"   ❌ ERROR: Unexpected response ({response.status_code})")
            print(f"   Response: {response.text[:200]}")
            return False
            
    except httpx.RequestError as e:
        print(f"   ❌ ERROR: Network error - {e}")
        return False
    
    # Test campaigns access
    print("\n3. Testing campaigns access...")
    try:
        # Klaviyo requires a channel filter - we'll filter for email campaigns
        response = httpx.get(
            "https://a.klaviyo.com/api/campaigns/?filter=equals(messages.channel,'email')",
            headers=headers,
            timeout=10.0
        )
        
        if response.status_code == 200:
            print("   ✅ Can access campaigns!")
            campaigns = response.json().get("data", [])
            print(f"   📊 Found {len(campaigns)} recent campaigns")
            
            if len(campaigns) == 0:
                print("   ⚠️  WARNING: No campaigns found in your account")
                print("   The app will work but won't have data to analyze")
            else:
                print(f"   Latest campaign: {campaigns[0].get('attributes', {}).get('name', 'Unknown')}")
                
        elif response.status_code == 403:
            print("   ❌ ERROR: No permission to read campaigns")
            print("   Go to Klaviyo → Settings → API Keys")
            print("   Make sure your key has 'Read: Campaigns' permission")
            return False
        else:
            print(f"   ❌ ERROR: Cannot access campaigns ({response.status_code})")
            print(f"   Response: {response.text[:200]}")
            return False
            
    except httpx.RequestError as e:
        print(f"   ❌ ERROR: Network error - {e}")
        return False
    
    # All tests passed
    print("\n" + "=" * 60)
    print("✅ ALL TESTS PASSED! Your API key is ready to use.")
    print("=" * 60)
    return True


if __name__ == "__main__":
    print("\nKlaviyo API Key Tester")
    print("=" * 60)
    
    if len(sys.argv) > 1:
        api_key = sys.argv[1]
    else:
        api_key = input("Enter your Klaviyo Private API Key: ").strip()
    
    if not api_key:
        print("❌ No API key provided!")
        print("\nUsage: python test_klaviyo_key.py YOUR_API_KEY")
        print("   or: python test_klaviyo_key.py")
        print("       (and enter key when prompted)")
        sys.exit(1)
    
    success = test_klaviyo_key(api_key)
    
    if success:
        print("\n🚀 Your key is ready to use in the Campaign Analyzer!")
        sys.exit(0)
    else:
        print("\n❌ Please fix the issues above and try again.")
        print("\nHow to create a proper API key:")
        print("1. Go to https://www.klaviyo.com")
        print("2. Settings → API Keys")
        print("3. Create Private API Key (NOT Public)")
        print("4. Enable permissions: Read: Campaigns, Read: Metrics")
        print("5. Copy the key and try again")
        sys.exit(1)
