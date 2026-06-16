from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import random
import re

app = Flask(__name__)
CORS(app)

# ============= TANISHQ PRODUCT DATABASE =============

TANISHQ_COLLECTIONS = {
    "rivaah": {
        "name": "Rivaah",
        "type": "Bridal Collection",
        "description": "Exquisite bridal jewelry inspired by Indian wedding traditions",
        "products": ["Necklace Sets", "Maang Tikka", "Bangles", "Earrings", "Nose Rings"],
        "price_range": "₹50,000 - ₹10,00,000+",
        "metal": "22K Gold, Diamond"
    },
    "mia": {
        "name": "Mia",
        "type": "Contemporary Collection",
        "description": "Modern, lightweight jewelry for everyday wear",
        "products": ["Rings", "Pendants", "Earrings", "Bracelets", "Chains"],
        "price_range": "₹15,000 - ₹1,50,000",
        "metal": "18K Gold, Diamond"
    },
    "golden_harvest": {
        "name": "Golden Harvest",
        "type": "Investment Collection",
        "description": "Pure gold coins and bars for investment",
        "products": ["Gold Coins (1g-100g)", "Gold Bars", "Silver Coins"],
        "price_range": "₹5,000 - ₹5,00,000+",
        "metal": "24K Gold (99.9% pure)"
    },
    "divyam": {
        "name": "Divyam",
        "type": "Temple Jewelry",
        "description": "Traditional temple jewelry with spiritual motifs",
        "products": ["Temple Necklaces", "Lakshmi Pendants", "Deity Coins"],
        "price_range": "₹30,000 - ₹5,00,000",
        "metal": "22K Gold"
    },
    "zoya": {
        "name": "Zoya",
        "type": "Luxury Diamond Collection",
        "description": "High-end diamond jewelry by Tanishq",
        "products": ["Solitaire Rings", "Diamond Necklaces", "Tennis Bracelets"],
        "price_range": "₹1,00,000 - ₹50,00,000+",
        "metal": "18K White Gold, Platinum"
    },
    "mangalsutra": {
        "name": "Mangalsutra Collection",
        "type": "Traditional",
        "description": "Modern and traditional mangalsutra designs",
        "products": ["Long Mangalsutra", "Short Mangalsutra", "Contemporary Designs"],
        "price_range": "₹25,000 - ₹2,00,000",
        "metal": "22K Gold, Diamond"
    }
}

GOLD_KARAT_INFO = {
    "24K": {"purity": 99.9, "percentage": 100, "description": "Pure gold, soft, best for investment"},
    "22K": {"purity": 91.6, "percentage": 91.6, "description": "Traditional Indian jewelry, durable"},
    "18K": {"purity": 75.0, "percentage": 75.0, "description": "Modern jewelry, more durable, less yellow"},
    "14K": {"purity": 58.3, "percentage": 58.3, "description": "Western jewelry, very durable"}
}

# Current approximate gold rates (₹ per gram)
CURRENT_GOLD_RATES = {
    "24K": 15464,
    "22K": 14175,
    "18K": 11598,
    "14K": 8515
}

MAKING_CHARGES = {
    "simple": {"percentage": 8, "description": "Plain gold jewelry"},
    "medium": {"percentage": 12, "description": "Medium work jewelry"},
    "heavy": {"percentage": 18, "description": "Heavy detailed work"},
    "studded": {"percentage": 25, "description": "Diamond/stone studded"}
}

# ============= HELPER FUNCTIONS =============

def calculate_gold_price(weight_grams, karat="22K", making_type="medium", gst=True):
    """Calculate total gold jewelry price"""
    try:
        rate_per_gram = CURRENT_GOLD_RATES.get(karat, CURRENT_GOLD_RATES["22K"])
        base_price = weight_grams * rate_per_gram
        
        making_percent = MAKING_CHARGES.get(making_type, MAKING_CHARGES["medium"])["percentage"]
        making_charges = (base_price * making_percent) / 100
        
        subtotal = base_price + making_charges
        gst_amount = (subtotal * 3) / 100 if gst else 0
        total_price = subtotal + gst_amount
        
        return {
            "weight": weight_grams,
            "karat": karat,
            "rate_per_gram": rate_per_gram,
            "gold_value": round(base_price, 2),
            "making_charges": round(making_charges, 2),
            "making_percentage": making_percent,
            "subtotal": round(subtotal, 2),
            "gst": round(gst_amount, 2),
            "total_price": round(total_price, 2)
        }
    except Exception as e:
        return {"error": str(e)}

def convert_karat(weight_grams, from_karat, to_karat):
    """Convert gold weight from one karat to another"""
    try:
        from_purity = GOLD_KARAT_INFO[from_karat]["percentage"] / 100
        to_purity = GOLD_KARAT_INFO[to_karat]["percentage"] / 100
        
        converted_weight = (weight_grams * from_purity) / to_purity
        
        return {
            "original_weight": weight_grams,
            "from_karat": from_karat,
            "to_karat": to_karat,
            "converted_weight": round(converted_weight, 2),
            "pure_gold_content": round(weight_grams * from_purity, 2)
        }
    except Exception as e:
        return {"error": str(e)}

def extract_numbers(text):
    """Extract numbers from text"""
    numbers = re.findall(r'\d+\.?\d*', text)
    return [float(n) for n in numbers]

# ============= CHATBOT RESPONSE FUNCTION =============

@app.route('/')
def home():
    return jsonify({
        "message": "Tanishq Jewelry Assistant API",
        "status": "Online",
        "features": ["Product Info", "Gold Calculator", "Karat Conversion", "Price Estimates"]
    })

@app.route('/api/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400
        
        user_message = data.get('message', '').strip()
        if not user_message:
            return jsonify({"error": "Message is required"}), 400
        
        bot_response = get_tanishq_response(user_message)
        
        print(f"User: {user_message}")
        print(f"Bot: {bot_response[:100]}...")
        print("-" * 50)
        
        return jsonify({
            "user_message": user_message,
            "bot_response": bot_response,
            "timestamp": datetime.now().isoformat()
        })
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({"error": str(e)}), 500

def get_tanishq_response(user_message):
    """Main chatbot logic for Tanishq - with BETTER FORMATTING"""
    message = user_message.lower().strip()
    
    # ========== GREETINGS ==========
    greetings = ['hello', 'hi', 'hey', 'namaste', 'good morning', 'good evening']
    if any(word in message for word in greetings):
        return """Namaste! Welcome to Tanishq - India's Most Trusted Jeweler!

I'm your Tanishq jewelry assistant. I can help you with:

💍 Product Information
   • Browse collections (Rivaah, Mia, Zoya, Divyam)
   • Wedding & bridal jewelry
   • Contemporary designs

💰 Gold Price Calculator
   • Calculate jewelry prices
   • Compare karat prices
   • Estimate making charges

📊 Karat Conversion
   • Convert between 24K, 22K, 18K, 14K
   • Calculate pure gold content
   • Understand gold purity

Try asking:
• "Calculate price for 10 grams 22K gold"
• "Tell me about Rivaah collection"
• "What is 22K gold?"
• "Current gold rate"

How can I help you today?"""

    # ========== GOLD PRICE CALCULATION ==========
    if any(word in message for word in ['calculate', 'price', 'cost', 'how much']):
        numbers = extract_numbers(message)
        
        karat = "22K"
        if '24k' in message or '24 k' in message:
            karat = "24K"
        elif '18k' in message or '18 k' in message:
            karat = "18K"
        elif '14k' in message or '14 k' in message:
            karat = "14K"
        
        making_type = "medium"
        if 'simple' in message or 'plain' in message:
            making_type = "simple"
        elif 'heavy' in message or 'detailed' in message:
            making_type = "heavy"
        elif 'diamond' in message or 'stone' in message or 'studded' in message:
            making_type = "studded"
        
        if numbers:
            weight = numbers[0]
            calc = calculate_gold_price(weight, karat, making_type)
            
            if 'error' in calc:
                return f"Sorry, I couldn't calculate the price. Error: {calc['error']}"
            
            return f"""💰 Gold Jewelry Price Calculation

📏 Details:
Weight: {calc['weight']} grams
Karat: {calc['karat']} ({GOLD_KARAT_INFO[karat]['purity']}% pure)
Rate: ₹{calc['rate_per_gram']}/gram

💵 Price Breakdown:
Gold Value: ₹{calc['gold_value']:,.2f}
Making Charges ({calc['making_percentage']}%): ₹{calc['making_charges']:,.2f}
Subtotal: ₹{calc['subtotal']:,.2f}
GST (3%): ₹{calc['gst']:,.2f}

✨ TOTAL PRICE: ₹{calc['total_price']:,.2f}

💡 Note: This is an approximate estimate. Actual prices may vary based on design complexity and daily gold rates.

Would you like to calculate for a different weight or karat?"""
        else:
            return f"""💰 Gold Price Calculator

To calculate jewelry price, tell me:
• Weight in grams
• Karat (22K, 18K, etc.)
• Making type (optional)

Examples:
• "Calculate price for 10 grams 22K gold"
• "How much for 25 grams 18K"
• "Price of 5 grams 24K"

📊 Current Rates (per gram):
• 24K Gold: ₹{CURRENT_GOLD_RATES['24K']}
• 22K Gold: ₹{CURRENT_GOLD_RATES['22K']}
• 18K Gold: ₹{CURRENT_GOLD_RATES['18K']}
• 14K Gold: ₹{CURRENT_GOLD_RATES['14K']}

What would you like to calculate?"""

    # ========== GOLD RATES ==========
    if 'gold rate' in message or 'current rate' in message or 'today rate' in message:
        return f"""📊 Today's Gold Rates (Per Gram)
Updated: {datetime.now().strftime('%B %d, %Y')}

24K Gold (99.9% Pure)
₹{CURRENT_GOLD_RATES['24K']}/gram
Best for: Investment, Gold coins

22K Gold (91.6% Pure)
₹{CURRENT_GOLD_RATES['22K']}/gram
Best for: Traditional jewelry, Wedding jewelry

18K Gold (75% Pure)
₹{CURRENT_GOLD_RATES['18K']}/gram
Best for: Contemporary designs, Diamond jewelry

14K Gold (58.3% Pure)
₹{CURRENT_GOLD_RATES['14K']}/gram
Best for: Daily wear, Durable jewelry

💡 Tips:
• Rates change daily based on international prices
• Making charges are additional (8-25%)
• GST of 3% applies on total

Want to calculate a price? Just ask!"""

    # ========== KARAT CONVERSION ==========
    if 'convert' in message or 'conversion' in message:
        numbers = extract_numbers(message)
        
        karats_mentioned = []
        for k in ['24K', '22K', '18K', '14K']:
            if k.lower() in message or k.replace('K', ' k') in message:
                karats_mentioned.append(k)
        
        if len(numbers) >= 1 and len(karats_mentioned) >= 2:
            weight = numbers[0]
            from_k = karats_mentioned[0]
            to_k = karats_mentioned[1]
            
            result = convert_karat(weight, from_k, to_k)
            
            if 'error' in result:
                return f"Sorry, couldn't convert. Error: {result['error']}"
            
            return f"""🔄 Karat Conversion Result

📏 Original:
{result['original_weight']} grams of {result['from_karat']}
Purity: {GOLD_KARAT_INFO[from_k]['purity']}%

➡️ Converted to {result['to_karat']}:
Weight: {result['converted_weight']} grams
Purity: {GOLD_KARAT_INFO[to_k]['purity']}%

💎 Pure Gold Content:
{result['pure_gold_content']} grams of 24K gold

💡 Explanation:
The pure gold content remains the same, but total weight changes based on purity.

Want to convert more weights?"""
        else:
            return """🔄 Gold Karat Conversion

I can convert gold weight between different karats!

Example queries:
• "Convert 10 grams 22K to 18K"
• "How much 18K equals 25 grams 22K"

📊 Karat Purity Guide:
• 24K = 99.9% pure (softest)
• 22K = 91.6% pure (traditional)
• 18K = 75% pure (modern)
• 14K = 58.3% pure (most durable)

What would you like to convert?"""

    # ========== KARAT INFORMATION ==========
    if any(word in message for word in ['karat', 'carat', 'purity', 'kt', '24k', '22k', '18k', '14k']):
        return f"""💎 Understanding Gold Karats

24K Gold - {GOLD_KARAT_INFO['24K']['purity']}% Pure
{GOLD_KARAT_INFO['24K']['description']}
Price: ₹{CURRENT_GOLD_RATES['24K']}/gram
Usage: Coins, bars, investment
Color: Brightest yellow

22K Gold - {GOLD_KARAT_INFO['22K']['purity']}% Pure
{GOLD_KARAT_INFO['22K']['description']}
Price: ₹{CURRENT_GOLD_RATES['22K']}/gram
Usage: Wedding jewelry, traditional
Color: Rich yellow

18K Gold - {GOLD_KARAT_INFO['18K']['purity']}% Pure
{GOLD_KARAT_INFO['18K']['description']}
Price: ₹{CURRENT_GOLD_RATES['18K']}/gram
Usage: Contemporary, diamond settings
Color: Lighter yellow

14K Gold - {GOLD_KARAT_INFO['14K']['purity']}% Pure
{GOLD_KARAT_INFO['14K']['description']}
Price: ₹{CURRENT_GOLD_RATES['14K']}/gram
Usage: Daily wear, Western designs
Color: Pale yellow

🤔 Which to Choose?
• Investment → 24K
• Wedding/Traditional → 22K
• Modern/Diamond → 18K
• Daily wear → 14K or 18K"""

    # ========== TANISHQ COLLECTIONS ==========
    collection_keywords = {
        'rivaah': 'rivaah', 'mia': 'mia', 'zoya': 'zoya',
        'divyam': 'divyam', 'golden harvest': 'golden_harvest',
        'mangalsutra': 'mangalsutra'
    }
    
    for keyword, collection_key in collection_keywords.items():
        if keyword in message:
            col = TANISHQ_COLLECTIONS[collection_key]
            products_list = "\n".join([f"   • {p}" for p in col['products']])
            
            return f"""✨ {col['name']} Collection

Type: {col['type']}

Description:
{col['description']}

Products Available:
{products_list}

Price Range: {col['price_range']}
Metal: {col['metal']}

Features:
• BIS Hallmarked
• Karatmeter certified
• Exchange facility
• Lifetime maintenance

Available at all Tanishq stores
Visit: www.tanishq.co.in

Would you like to:
• Calculate prices?
• See other collections?
• Find nearest store?"""

    # ========== ALL COLLECTIONS ==========
    if 'collection' in message or 'browse' in message or 'show all' in message:
        collections_text = ""
        for key, col in TANISHQ_COLLECTIONS.items():
            collections_text += f"\n{col['name']} - {col['type']}\n{col['description']}\nPrice: {col['price_range']}\n"
        
        return f"""🛍️ Tanishq Collections
{collections_text}
💡 Want to know more?
Ask about any collection:
• "Tell me about Rivaah"
• "What is Mia collection?"
• "Show me Zoya"

Or calculate prices for any design!"""

    # ========== BRIDAL/WEDDING JEWELRY ==========
    if any(word in message for word in ['bridal', 'wedding', 'marriage', 'bride', 'shaadi']):
        return """💍 Tanishq Bridal & Wedding Jewelry

🌟 Rivaah - Premium Bridal Collection
Temple jewelry, Traditional sets, Modern designs
Price: ₹50,000 - ₹10,00,000+

👰 Complete Bridal Package:
   • Long necklace (Rani haar)
   • Short necklace (Choker)
   • Maang tikka
   • Earrings
   • Nose ring
   • Bangles set
   • Kamarbandh
   • Hand ornaments

💰 Budget Planning:
   Light set: ₹1,00,000 - ₹2,50,000
   Medium set: ₹2,50,000 - ₹5,00,000
   Heavy set: ₹5,00,000 - ₹15,00,000+

🎁 Special Services:
   • Bridal consultation
   • Custom designs
   • Trial sessions
   • Home delivery
   • Post-wedding exchanges

Want to calculate prices or see designs?"""

    # ========== MAKING CHARGES ==========
    if 'making charge' in message or 'making charges' in message:
        return f"""🔨 Tanishq Making Charges

Making charges depend on design complexity:

Simple/Plain Work ({MAKING_CHARGES['simple']['percentage']}%)
{MAKING_CHARGES['simple']['description']}
Examples: Plain chains, simple rings

Medium Work ({MAKING_CHARGES['medium']['percentage']}%)
{MAKING_CHARGES['medium']['description']}
Examples: Light carved designs

Heavy Work ({MAKING_CHARGES['heavy']['percentage']}%)
{MAKING_CHARGES['heavy']['description']}
Examples: Temple jewelry, bridal sets

Studded Jewelry ({MAKING_CHARGES['studded']['percentage']}%)
{MAKING_CHARGES['studded']['description']}
Examples: Diamond jewelry

💡 Example Calculation:
10 grams 22K @ ₹{CURRENT_GOLD_RATES['22K']}/g = ₹{CURRENT_GOLD_RATES['22K'] * 10}
Making (12%) = ₹{int(CURRENT_GOLD_RATES['22K'] * 10 * 0.12)}
GST (3%) = ₹{int(CURRENT_GOLD_RATES['22K'] * 10 * 1.12 * 0.03)}
Total ≈ ₹{int(CURRENT_GOLD_RATES['22K'] * 10 * 1.12 * 1.03)}

Want to calculate for your jewelry?"""

    # ========== HELP ==========
    if 'help' in message or 'what can you do' in message:
        return """🤖 Tanishq Assistant - How I Can Help

💰 Price Calculations:
   • "Calculate price for 10 grams 22K"
   • "How much for 25g 18K gold"

📊 Gold Rates:
   • "Current gold rate"
   • "Today's 22K price"

🔄 Karat Conversion:
   • "Convert 10g 22K to 18K"
   • "What is 22K purity"

🛍️ Products & Collections:
   • "Tell me about Rivaah"
   • "Show bridal jewelry"
   • "Diamond options"

💎 Information:
   • "Making charges"
   • "Hallmark information"
   • "Gold investment tips"

Try asking anything about gold or jewelry!"""

    # ========== THANK YOU ==========
    if any(word in message for word in ['thank', 'thanks']):
        return "You're welcome! Happy to help with your jewelry needs. Visit www.tanishq.co.in or call 1800-266-0123. Have a great day!"

    # ========== GOODBYE ==========
    if any(word in message for word in ['bye', 'goodbye']):
        return "Thank you for choosing Tanishq! Visit www.tanishq.co.in or your nearest store. Have a wonderful day!"

    # ========== DEFAULT RESPONSE ==========
    return f"""I can help you with:

💍 Try asking:
• "Calculate price for 10 grams 22K gold"
• "Current gold rate"
• "Tell me about Rivaah collection"
• "Convert 15g 22K to 18K"
• "Bridal jewelry options"

📊 Quick Info:
22K Gold: ₹{CURRENT_GOLD_RATES['22K']}/gram
18K Gold: ₹{CURRENT_GOLD_RATES['18K']}/gram

How can I assist you?"""

if __name__ == '__main__':
    print("=" * 70)
    print("💍 TANISHQ JEWELRY ASSISTANT")
    print("=" * 70)
    print("Server: http://127.0.0.1:5000")
    print("=" * 70)
    print()
    
    app.run(debug=True, port=5000, host='127.0.0.1')