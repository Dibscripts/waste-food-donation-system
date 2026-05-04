import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from .ml_predictor import predict_surplus

@csrf_exempt
@login_required
def api_predict(request):
    if request.method != 'POST':
        return JsonResponse({'success': False, 'error': 'Method not allowed'}, status=405)
        
    try:
        data = json.loads(request.body)
        category = data.get('category', 'Cooked Food')
        hour = data.get('hour', None)
        
        if hour is not None:
            hour = int(hour)
            
        result = predict_surplus(donor_id=request.user.id, category=category, hour=hour)
        return JsonResponse({'success': True, 'data': result})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
