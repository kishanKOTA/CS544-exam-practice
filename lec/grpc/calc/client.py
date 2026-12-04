import grpc
from concurrent import futures
import math_pb2_grpc, math_pb2

channel = grpc.insecure_channel("localhost:5440")
stub = math_pb2_grpc.CalcStub(channel)

result = stub.Mult(math_pb2.MultReq(x=3, y=4))
print(result)

result = stub.MultMany(math_pb2.MultManyReq(nums=[1,2,3,4,5]))
print(result)
