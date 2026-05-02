import logging
import time
import traceback
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    记录所有 HTTP 请求的中间件
    """
    
    def process_request(self, request):
        request.start_time = time.time()
        request._body = request.body
        
        user = getattr(request, 'user', None)
        user_info = f"User: {user.username if user and user.is_authenticated else 'Anonymous'}"
        
        logger.info(
            f"[REQUEST START] {request.method} {request.path} | {user_info} | "
            f"IP: {request.META.get('REMOTE_ADDR')} | "
            f"Content-Type: {request.META.get('CONTENT_TYPE', 'N/A')}"
        )
        
        if request.method in ['POST', 'PUT', 'PATCH'] and request.body:
            try:
                import json
                body_str = request.body.decode('utf-8')
                body_data = json.loads(body_str)
                if 'password' in body_data:
                    body_data['password'] = '***'
                if 'token' in body_data:
                    body_data['token'] = '***'
                logger.debug(f"[REQUEST BODY] {json.dumps(body_data, ensure_ascii=False)}")
            except Exception:
                logger.debug(f"[REQUEST BODY] (non-JSON or too large)")
        
        return None
    
    def process_response(self, request, response):
        duration = int((time.time() - request.start_time) * 1000)
        
        user = getattr(request, 'user', None)
        user_info = f"User: {user.username if user and user.is_authenticated else 'Anonymous'}"
        
        status_code = response.status_code
        status_color = "OK" if 200 <= status_code < 300 else "REDIRECT" if 300 <= status_code < 400 else "CLIENT_ERROR" if 400 <= status_code < 500 else "SERVER_ERROR"
        
        logger.info(
            f"[REQUEST END] {request.method} {request.path} | "
            f"Status: {status_code} ({status_color}) | "
            f"Duration: {duration}ms | {user_info}"
        )
        
        if 400 <= status_code < 600:
            try:
                import json
                if hasattr(response, 'content'):
                    response_body = response.content.decode('utf-8')
                    if len(response_body) > 500:
                        response_body = response_body[:500] + '...'
                    logger.warning(f"[RESPONSE ERROR] {status_code} | Body: {response_body}")
            except Exception:
                pass
        
        return response
    
    def process_exception(self, request, exception):
        duration = int((time.time() - request.start_time) * 1000)
        
        user = getattr(request, 'user', None)
        user_info = f"User: {user.username if user and user.is_authenticated else 'Anonymous'}"
        
        logger.error(
            f"[REQUEST EXCEPTION] {request.method} {request.path} | "
            f"Exception: {str(exception)} | Duration: {duration}ms | {user_info}"
        )
        logger.error(f"[EXCEPTION TRACEBACK]\n{traceback.format_exc()}")
        
        return JsonResponse(
            {
                'error': '服务器内部错误',
                'detail': str(exception),
            },
            status=500
        )


class ExceptionHandlerMiddleware(MiddlewareMixin):
    """
    全局异常处理中间件
    """
    
    def process_exception(self, request, exception):
        import logging
        logger = logging.getLogger('apps')
        
        logger.error(f"Unhandled exception in {request.path}: {str(exception)}")
        logger.error(traceback.format_exc())
        
        return JsonResponse(
            {
                'code': 500,
                'message': f'服务器内部错误: {str(exception)}',
            },
            status=500
        )
