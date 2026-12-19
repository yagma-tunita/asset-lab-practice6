package com.locker.application;

public interface OrderService {
    String pickup(String pickupCode);
    String dropoff(String courierId, String lockerCode);
}
