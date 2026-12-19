package com.locker.presentation;

import com.locker.application.OrderService;

public class OrderController {
    private final OrderService orderService;

    public OrderController(OrderService orderService) {
        this.orderService = orderService;
    }

    public String pickup(String pickupCode) {
        return orderService.pickup(pickupCode);
    }

    public String dropoff(String courierId, String lockerCode) {
        return orderService.dropoff(courierId, lockerCode);
    }
}
