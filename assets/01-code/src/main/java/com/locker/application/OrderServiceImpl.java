package com.locker.application;

public class OrderServiceImpl implements OrderService {
    private final CellService cellService;
    private final NotificationService notificationService;

    public OrderServiceImpl(CellService cellService, NotificationService notificationService) {
        this.cellService = cellService;
        this.notificationService = notificationService;
    }

    @Override
    public String pickup(String pickupCode) {
        String status = cellService.getStatus(pickupCode);
        if (!"OCCUPIED".equals(status)) {
            throw new IllegalStateException("cell not occupied");
        }
        cellService.open(pickupCode);
        notificationService.notify("user", "PICKUP", "pickup success");
        return "OK";
    }

    @Override
    public String dropoff(String courierId, String lockerCode) {
        if (!"IDLE".equals(cellService.getStatus(lockerCode))) {
            throw new IllegalStateException("cell not idle");
        }
        return "OK";
    }
}
