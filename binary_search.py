import requests
import time

BARGAIN_PERSENT = 1.05

def check_lowest_bargain_price(order_id, price, cookies):
    url = f'https://XXX/api/market/buyer_bargain/create/preview?sell_order_id={order_id}&price={price}'
    response = requests.get(url, cookies=cookies).json()
    code = response.get("code", "")
    data = response.get("data", {})

    if code == "SellOrder Not Allow Bargain":
        print(f"Item {price} does not allow bargaining anymore.", response)
        return {"status": "not_allowed", "valid": False, "response": response}

    if code == "Bargain Price Invalid" and "too frequent" in response.get("error", "").lower():
        print("Bargain requests are too frequent, waiting for 60 seconds...", response)
        time.sleep(60)
        return check_lowest_bargain_price(order_id, price, cookies)

    if code != "OK":
        print(f"Item {price} has encountered an error.", response)
        return {"status": "error", "valid": False, "response": response}

    if data.get("pay_confirm"):
        print(f"Item {price} is not the lowest for bargaining.", response)
        return {"status": "confirm", "valid": True, "response": response}

    pay_methods = data.get("pay_methods", [])
    if pay_methods:
        pay_method = pay_methods[0]
        if not pay_method.get("enough", True):
            print(f"Item {price} has insufficient balance for bargaining.", response)
            return {"status": "insufficient_balance", "valid": False, "response": response}

    print(f"Item {price} is lowest for bargaining.", response)
    return {"status": "ok", "valid": True, "response": response}

def find_lowest_bargain_price(order_id, lowest_price, cookies, for_rebaragin = False):
    initial_high_price = round(lowest_price / BARGAIN_PERSENT * 1.25, 2)
    if for_rebaragin:
        left = lowest_price
    else:
        left = round(lowest_price / BARGAIN_PERSENT, 2)
    right = initial_high_price
    best_price = right

    while left < right:
        mid_price = round((left + right) / 2 , 2)
        
        result = check_lowest_bargain_price(order_id, mid_price, cookies)
        if not result["valid"]:
            raise Exception(f"Error checking price: {result['status']}, response: {result['response']}")
        
        if result["status"] == "ok":
            best_price = mid_price
            right = mid_price - 0.2
        else:
            left = mid_price + 0.2

    final_price = best_price

    if final_price < lowest_price:
        final_price = lowest_price

    print(f"Lowest bargain price found: {final_price}")
    return final_price