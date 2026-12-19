package com.locker.presentation;

import com.locker.application.NotificationService;

public class NotificationController {
    private final NotificationService notificationService;

    public NotificationController(NotificationService notificationService) {
        this.notificationService = notificationService;
    }

    public String sendNotification(String userId, String type, String content) {
        notificationService.notify(userId, type, content);
        return "ACCEPTED";
    }
}
