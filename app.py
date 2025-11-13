from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)


# 核心计算逻辑：
def calculate_demand(price, is_luxury, scarcity, marketing):
    if is_luxury:
        if price < 40:
            # === 修正点: 降低低价区的惩罚系数 (2.5 -> 1.5; 0.3 -> 0.15) ===
            # 这样奢侈品在价格低于40时，不会因为轻微的稀缺性不足而立即清零。
            return max(0, 100 - price * 1.5 - (100 - scarcity) * 0.15)
        elif 40 <= price < 60:
            return max(0, 80 - (price - 40) * 0.5 + scarcity * 0.2 + marketing * 0.3)
        else:
            vebleen_bonus = (price - 60) * 0.8
            scarcity_bonus = scarcity * 0.4
            marketing_bonus = marketing * 0.25
            return min(120, 50 + vebleen_bonus + scarcity_bonus + marketing_bonus)
    else:
        return max(0, 150 - price * 1.8 + marketing * 0.2)


def calculate_brand_value(is_luxury, price, scarcity):
    if is_luxury:
        return min(100, (price - 20) * 1.2 + scarcity * 0.5)
    else:
        return max(0, 60 - (price - 50) * 0.5)


@app.route('/')
def index():
    return render_template('index.html')


# 实时数据接口 (单位修正后的逻辑，无需再次修改)
@app.route('/calculate', methods=['POST'])
def calculate():
    data = request.get_json()
    price = data['price']
    is_luxury = data['isLuxury']
    scarcity = data['scarcity']
    marketing = data['marketing']

    demand = calculate_demand(price, is_luxury, scarcity, marketing)
    revenue = price * demand
    total_cost = (20 * demand) + marketing
    profit = revenue - total_cost
    brand_value = calculate_brand_value(is_luxury, price, scarcity)

    # 获取利润状态用于前端解释
    profit_status = '盈利' if profit > 0 else '亏损'

    return jsonify({
        'demand': round(demand, 1),
        'revenue': round(revenue, 1),
        'profit': round(profit, 1),
        'brandValue': round(brand_value, 1),
        'profitStatus': profit_status  # 返回利润状态
    })


# 图表数据接口 (无需修改)
@app.route('/chart-data', methods=['POST'])
def chart_data():
    data = request.get_json()
    is_luxury = data['isLuxury']
    scarcity = data['scarcity']
    marketing = data['marketing']

    chart_data = []
    for price in range(10, 151, 5):
        demand = calculate_demand(price, is_luxury, scarcity, marketing)
        revenue = price * demand
        total_cost = (20 * demand) + marketing
        profit = revenue - total_cost

        chart_data.append({
            'price': price,
            'demand': round(demand, 1),
            'profit': round(profit, 1)
        })

    return jsonify(chart_data)


if __name__ == '__main__':
    app.run(debug=True)