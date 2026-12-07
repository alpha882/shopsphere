from fastapi import FastAPI,Request,Response
from fastapi.middleware.cors import CORSMiddleware
import httpx
from .config import USER_SERVICE_URL,PRODUCT_SERVICE_URL,ORDER_SERVICE_URL,PAYMENT_SERVICE_URL
app=FastAPI(title="API Gateway")
app.add_middleware(CORSMiddleware,allow_origins=["*"],allow_credentials=False,allow_methods=["*"],allow_headers=["*"])
ROUTES={"users":USER_SERVICE_URL,"products":PRODUCT_SERVICE_URL,"orders":ORDER_SERVICE_URL,"payments":PAYMENT_SERVICE_URL}
@app.api_route("/{service}/{path:path}",methods=["GET","POST","PUT","PATCH","DELETE"])
async def proxy(service:str,path:str,request:Request):
 if service not in ROUTES:return Response(status_code=404,content="Unknown service")
 url=f"{ROUTES[service]}/{service}/{path}"
 if not path:url=f"{ROUTES[service]}/{service}"
 body=await request.body()
 headers={k:v for k,v in request.headers.items() if k.lower() not in {"host","content-length"}}
 try:
  async with httpx.AsyncClient(timeout=30) as client:
   upstream=await client.request(request.method,url,params=request.query_params,content=body,headers=headers)
  excluded={"content-encoding","transfer-encoding","connection"}
  out_headers={k:v for k,v in upstream.headers.items() if k.lower() not in excluded}
  return Response(content=upstream.content,status_code=upstream.status_code,headers=out_headers,media_type=upstream.headers.get("content-type"))
 except httpx.RequestError:return Response(status_code=503,content='{"detail":"Service temporarily unavailable"}',media_type="application/json")
@app.get("/health")
def health():return {"status":"ok"}
