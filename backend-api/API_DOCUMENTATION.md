# Radio ISTIC Backend API Documentation

## Base URL
```
http://localhost:5000/api
```

---

## 📋 Table of Contents
1. [Authentication Routes](#authentication-routes)
2. [Members Routes](#members-routes)
3. [Events Routes](#events-routes)
4. [Chat Routes](#chat-routes)
5. [Comments Routes](#comments-routes)
6. [Club Life Routes](#club-life-routes)
7. [Media Routes](#media-routes)
8. [Sponsors Routes](#sponsors-routes)

---

## 🔐 Authentication Routes
**Base Path:** `/api/auth`

### 1. Register User
- **Endpoint:** `POST /api/auth/register`
- **Access:** Public
- **Description:** Register a new user account
- **Request Body:**
  ```json
  {
    "firstName": "string (required)",
    "lastName": "string (required)",
    "email": "string (required, valid email)",
    "password": "string (required, min 6 chars)",
    "phone": "string (optional)",
    "field": "string (required, enum: ['GLSI', 'IRS', 'LISI', 'LAI', 'IOT', 'LT'])",
    "year": "integer (required, 1-3)",
    "motivation": "string (optional)",
    "projects": "array (optional)",
    "skills": "array (optional)"
  }
  ```
- **Response (201):**
  ```json
  {
    "success": true,
    "message": "User registered successfully",
    "token": "JWT_TOKEN",
    "user": {
      "id": "user_id",
      "firstName": "string",
      "lastName": "string",
      "email": "string",
      "field": "string",
      "year": 1,
      "role": "member",
      "avatar": "string"
    }
  }
  ```

### 2. Login User
- **Endpoint:** `POST /api/auth/login`
- **Access:** Public
- **Description:** Login with email and password
- **Request Body:**
  ```json
  {
    "email": "string (required, valid email)",
    "password": "string (required)"
  }
  ```
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Login successful",
    "token": "JWT_TOKEN",
    "user": {
      "id": "user_id",
      "firstName": "string",
      "lastName": "string",
      "email": "string",
      "role": "string",
      "isBureau": false,
      "points": 0
    }
  }
  ```

### 3. Get Current User
- **Endpoint:** `GET /api/auth/me`
- **Access:** Private (requires authentication)
- **Description:** Get current logged-in user profile
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "user": {
      "id": "user_id",
      "firstName": "string",
      "lastName": "string",
      "email": "string",
      "role": "string",
      "avatar": "string",
      "points": 0
    }
  }
  ```

### 4. Update Profile
- **Endpoint:** `PUT /api/auth/update-profile`
- **Access:** Private
- **Description:** Update user profile information
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Request Body:**
  ```json
  {
    "firstName": "string (optional)",
    "lastName": "string (optional)",
    "phone": "string (optional)",
    "field": "string (optional, enum)",
    "year": "integer (optional, 1-3)",
    "motivation": "string (optional)",
    "projects": "array (optional)",
    "skills": "array (optional)",
    "avatar": "string (optional)"
  }
  ```
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Profile updated successfully",
    "user": { /* updated user object */ }
  }
  ```

### 5. Change Password
- **Endpoint:** `PUT /api/auth/change-password`
- **Access:** Private
- **Description:** Change user password
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Request Body:**
  ```json
  {
    "currentPassword": "string (required)",
    "newPassword": "string (required, min 6 chars)"
  }
  ```
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Password changed successfully"
  }
  ```

### 6. Upload Avatar
- **Endpoint:** `POST /api/auth/upload-avatar`
- **Access:** Private (rate limited: 10 uploads/hour)
- **Description:** Upload user avatar image
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Request:** `multipart/form-data`
  - Field: `avatar` (file)
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Avatar uploaded successfully",
    "avatarUrl": "/uploads/avatars/filename",
    "user": { /* updated user object */ }
  }
  ```

---

## 👥 Members Routes
**Base Path:** `/api/members`

### 1. Get All Members
- **Endpoint:** `GET /api/members`
- **Access:** Public (basic info) / Private (detailed info)
- **Description:** Get all active members with filtering and pagination
- **Query Parameters:**
  - `field`: Filter by field (GLSI, IRS, etc.)
  - `year`: Filter by year (1, 2, 3)
  - `status`: Filter by status
  - `search`: Search by name or email
  - `page`: Page number (default: 1)
  - `limit`: Items per page (default: 50)
  - `sort`: Sort field (default: -points)
- **Response (200):**
  ```json
  {
    "success": true,
    "count": 50,
    "total": 150,
    "page": 1,
    "pages": 3,
    "members": [
      {
        "id": "member_id",
        "firstName": "string",
        "lastName": "string",
        "email": "string",
        "avatar": "string",
        "field": "string",
        "year": 1,
        "points": 0,
        "role": "member",
        "isBureau": false
      }
    ]
  }
  ```

### 2. Get Leaderboard
- **Endpoint:** `GET /api/members/leaderboard`
- **Access:** Public
- **Description:** Get top members by points
- **Query Parameters:**
  - `limit`: Number of top members (default: 10)
- **Response (200):**
  ```json
  {
    "success": true,
    "leaderboard": [
      {
        "firstName": "string",
        "lastName": "string",
        "avatar": "string",
        "field": "string",
        "year": 1,
        "points": 100,
        "role": "string",
        "isBureau": false
      }
    ]
  }
  ```

### 3. Get Bureau Members
- **Endpoint:** `GET /api/members/bureau`
- **Access:** Public
- **Description:** Get all bureau members
- **Response (200):**
  ```json
  {
    "success": true,
    "count": 8,
    "members": [ /* bureau members array */ ]
  }
  ```

### 4. Get Member Statistics
- **Endpoint:** `GET /api/members/stats`
- **Access:** Public
- **Description:** Get member statistics
- **Response (200):**
  ```json
  {
    "success": true,
    "stats": {
      "total": 150,
      "online": 12,
      "bureau": 8,
      "byField": [
        { "_id": "GLSI", "count": 45 },
        { "_id": "IRS", "count": 38 }
      ],
      "byYear": [
        { "_id": 1, "count": 50 },
        { "_id": 2, "count": 60 }
      ]
    }
  }
  ```

### 5. Get Single Member
- **Endpoint:** `GET /api/members/:id`
- **Access:** Public
- **Description:** Get single member by ID
- **Response (200):**
  ```json
  {
    "success": true,
    "member": { /* member object */ }
  }
  ```

### 6. Update Member Points
- **Endpoint:** `PUT /api/members/:id/points`
- **Access:** Private (admin, president, vice-president)
- **Description:** Update member points
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Request Body:**
  ```json
  {
    "points": 10,
    "action": "add" // or "set", "subtract"
  }
  ```
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Points updated successfully",
    "member": { /* updated member object */ }
  }
  ```

### 7. Update Member Role
- **Endpoint:** `PUT /api/members/:id/role`
- **Access:** Private (admin only)
- **Description:** Update member role and bureau status
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Request Body:**
  ```json
  {
    "role": "president",
    "isBureau": true
  }
  ```
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Role updated successfully",
    "member": { /* updated member object */ }
  }
  ```

### 8. Deactivate Member
- **Endpoint:** `DELETE /api/members/:id`
- **Access:** Private (admin only)
- **Description:** Soft delete/deactivate member
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Member deactivated successfully"
  }
  ```

---

## 📅 Events Routes
**Base Path:** `/api/events`

### 1. Get All Events
- **Endpoint:** `GET /api/events`
- **Access:** Public
- **Description:** Get all events with filtering and pagination
- **Query Parameters:**
  - `category`: Filter by category (Sport, Podcast, Social Events, Voyage, Training, Other)
  - `status`: Filter by status (draft, published, ongoing, completed, cancelled)
  - `upcoming`: Get upcoming events (true/false)
  - `page`: Page number (default: 1)
  - `limit`: Items per page (default: 20)
  - `sort`: Sort field (default: -startDate)
- **Response (200):**
  ```json
  {
    "success": true,
    "count": 20,
    "total": 45,
    "page": 1,
    "pages": 3,
    "events": [
      {
        "id": "event_id",
        "title": "string",
        "description": "string",
        "category": "Sport",
        "startDate": "2025-12-15T10:00:00Z",
        "endDate": "2025-12-15T18:00:00Z",
        "location": "string",
        "capacity": 50,
        "registeredCount": 25,
        "waitlistCount": 5,
        "status": "published",
        "organizer": {
          "firstName": "string",
          "lastName": "string",
          "avatar": "string"
        },
        "participants": [],
        "image": "string",
        "price": 0
      }
    ]
  }
  ```

### 2. Get Single Event
- **Endpoint:** `GET /api/events/:id`
- **Access:** Public
- **Description:** Get single event with full details
- **Response (200):**
  ```json
  {
    "success": true,
    "event": {
      "id": "event_id",
      "title": "string",
      "description": "string",
      "category": "Sport",
      "startDate": "2025-12-15T10:00:00Z",
      "endDate": "2025-12-15T18:00:00Z",
      "location": "string",
      "capacity": 50,
      "organizer": { /* full organizer object */ },
      "participants": [ /* array of participant objects */ ],
      "waitlist": [ /* array of waitlisted users */ ],
      "status": "published"
    }
  }
  ```

### 3. Create Event
- **Endpoint:** `POST /api/events`
- **Access:** Private (admin, president, vice-president, events-organizer)
- **Description:** Create new event
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Request Body:**
  ```json
  {
    "title": "string (required)",
    "description": "string (required)",
    "category": "string (required, enum)",
    "startDate": "ISO8601 date (required)",
    "endDate": "ISO8601 date (optional)",
    "location": "string (required)",
    "capacity": "integer (optional)",
    "price": "number (optional, default: 0)",
    "image": "string (optional)",
    "requiresRegistration": "boolean (optional)"
  }
  ```
- **Response (201):**
  ```json
  {
    "success": true,
    "message": "Event created successfully",
    "event": { /* created event object */ }
  }
  ```

### 4. Update Event
- **Endpoint:** `PUT /api/events/:id`
- **Access:** Private (event organizer, admin, president, vice-president)
- **Description:** Update event details
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Request Body:** (all fields optional)
  ```json
  {
    "title": "string",
    "description": "string",
    "category": "string",
    "startDate": "ISO8601 date",
    "endDate": "ISO8601 date",
    "location": "string",
    "capacity": "integer",
    "status": "string"
  }
  ```
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Event updated successfully",
    "event": { /* updated event object */ }
  }
  ```

### 5. Register for Event
- **Endpoint:** `POST /api/events/:id/register`
- **Access:** Private
- **Description:** Register current user for event
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Successfully registered for event",
    "event": { /* updated event object */ }
  }
  ```
  **Or if added to waitlist (200):**
  ```json
  {
    "success": true,
    "message": "Event full. Added to waitlist",
    "onWaitlist": true,
    "event": { /* event object */ }
  }
  ```

### 6. Unregister from Event
- **Endpoint:** `POST /api/events/:id/unregister`
- **Access:** Private
- **Description:** Remove current user from event
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Successfully unregistered from event",
    "event": { /* updated event object */ }
  }
  ```

### 7. Delete Event
- **Endpoint:** `DELETE /api/events/:id`
- **Access:** Private (event organizer, admin, president)
- **Description:** Delete event
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Event deleted successfully"
  }
  ```

### 8. Get Event Statistics
- **Endpoint:** `GET /api/events/stats/overview`
- **Access:** Public
- **Description:** Get event statistics overview
- **Response (200):**
  ```json
  {
    "success": true,
    "stats": {
      "total": 45,
      "upcoming": 12,
      "completed": 30,
      "byCategory": [
        { "_id": "Sport", "count": 15 },
        { "_id": "Training", "count": 10 }
      ]
    }
  }
  ```

---

## 💬 Chat Routes
**Base Path:** `/api/chat`
**Note:** All chat routes require authentication

### 1. Get All Conversations
- **Endpoint:** `GET /api/chat/conversations`
- **Access:** Private
- **Description:** Get all conversations for logged-in user
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "count": 5,
    "conversations": [
      {
        "id": "conversation_id",
        "participants": [
          {
            "firstName": "string",
            "lastName": "string",
            "avatar": "string",
            "status": "online"
          }
        ],
        "lastMessage": {
          "content": "string",
          "createdAt": "2025-11-15T10:00:00Z"
        },
        "lastMessageTimestamp": "2025-11-15T10:00:00Z",
        "isGroup": false,
        "groupName": null,
        "unreadCount": 3
      }
    ]
  }
  ```

### 2. Get Single Conversation
- **Endpoint:** `GET /api/chat/conversations/:id`
- **Access:** Private
- **Description:** Get conversation with all messages
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "conversation": {
      "id": "conversation_id",
      "participants": [ /* participant objects */ ],
      "isGroup": false,
      "groupName": null
    },
    "messages": [
      {
        "id": "message_id",
        "sender": {
          "firstName": "string",
          "lastName": "string",
          "avatar": "string"
        },
        "content": "string",
        "type": "text",
        "createdAt": "2025-11-15T10:00:00Z",
        "readBy": [
          {
            "user": "user_id",
            "readAt": "2025-11-15T10:05:00Z"
          }
        ]
      }
    ]
  }
  ```

### 3. Create Conversation
- **Endpoint:** `POST /api/chat/conversations`
- **Access:** Private
- **Description:** Create new conversation or get existing one
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Request Body:**
  ```json
  {
    "participantIds": ["user_id1", "user_id2"],
    "isGroup": false,
    "groupName": "string (optional, required if isGroup=true)"
  }
  ```
- **Response (201):**
  ```json
  {
    "success": true,
    "conversation": { /* conversation object */ }
  }
  ```

### 4. Send Message
- **Endpoint:** `POST /api/chat/messages`
- **Access:** Private
- **Description:** Send a message in a conversation
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Request Body:**
  ```json
  {
    "conversationId": "string (required)",
    "content": "string (required)",
    "type": "text (optional, default: text)",
    "mediaUrl": "string (optional)"
  }
  ```
- **Response (201):**
  ```json
  {
    "success": true,
    "message": {
      "id": "message_id",
      "sender": { /* sender object */ },
      "content": "string",
      "type": "text",
      "createdAt": "2025-11-15T10:00:00Z"
    }
  }
  ```

### 5. Mark Message as Read
- **Endpoint:** `PUT /api/chat/messages/:id/read`
- **Access:** Private
- **Description:** Mark message as read by current user
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Message marked as read"
  }
  ```

### 6. Delete Message
- **Endpoint:** `DELETE /api/chat/messages/:id`
- **Access:** Private (message sender only)
- **Description:** Soft delete message
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Message deleted successfully"
  }
  ```

### 7. Get Unread Count
- **Endpoint:** `GET /api/chat/unread-count`
- **Access:** Private
- **Description:** Get total unread message count for user
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "unreadCount": 15
  }
  ```

---

## 💭 Comments Routes
**Base Path:** `/api/comments`

### 1. Get Event Comments
- **Endpoint:** `GET /api/comments/event/:eventId`
- **Access:** Public
- **Description:** Get all comments for an event
- **Query Parameters:**
  - `page`: Page number (default: 1)
  - `limit`: Items per page (default: 20)
  - `sort`: Sort field (default: -createdAt)
- **Response (200):**
  ```json
  {
    "success": true,
    "data": [
      {
        "id": "comment_id",
        "eventId": "event_id",
        "userId": {
          "name": "string",
          "avatar": "string",
          "email": "string"
        },
        "content": "string",
        "likes": ["user_id1", "user_id2"],
        "replies": [
          {
            "id": "reply_id",
            "content": "string",
            "userId": { /* user object */ },
            "createdAt": "2025-11-15T10:00:00Z"
          }
        ],
        "edited": false,
        "editedAt": null,
        "createdAt": "2025-11-15T10:00:00Z"
      }
    ],
    "pagination": {
      "page": 1,
      "limit": 20,
      "total": 50,
      "pages": 3
    }
  }
  ```

### 2. Add Comment
- **Endpoint:** `POST /api/comments/event/:eventId`
- **Access:** Private
- **Description:** Add comment to an event
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Request Body:**
  ```json
  {
    "content": "string (required, max 1000 chars)",
    "replyTo": "comment_id (optional, for replies)"
  }
  ```
- **Response (201):**
  ```json
  {
    "success": true,
    "data": { /* created comment object */ },
    "message": "Commentaire ajouté avec succès"
  }
  ```

### 3. Edit Comment
- **Endpoint:** `PUT /api/comments/:commentId`
- **Access:** Private (comment owner only)
- **Description:** Edit own comment
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Request Body:**
  ```json
  {
    "content": "string (required, max 1000 chars)"
  }
  ```
- **Response (200):**
  ```json
  {
    "success": true,
    "data": { /* updated comment object */ },
    "message": "Commentaire modifié avec succès"
  }
  ```

### 4. Delete Comment
- **Endpoint:** `DELETE /api/comments/:commentId`
- **Access:** Private (comment owner only)
- **Description:** Delete own comment (and all replies)
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Commentaire supprimé avec succès"
  }
  ```

### 5. Like/Unlike Comment
- **Endpoint:** `POST /api/comments/:commentId/like`
- **Access:** Private
- **Description:** Toggle like on a comment
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "data": { /* updated comment object */ },
    "action": "liked", // or "unliked"
    "message": "Commentaire aimé"
  }
  ```

---

## 🎭 Club Life Routes
**Base Path:** `/api/club-life`

### 1. Get All Club Life Events
- **Endpoint:** `GET /api/club-life`
- **Access:** Public
- **Description:** Get all club life events/activities
- **Response (200):**
  ```json
  {
    "success": true,
    "events": [
      {
        "id": 1,
        "type": "workshop",
        "title": "string",
        "description": "string",
        "date": "2025-12-15",
        "votes": {
          "up": 45,
          "down": 3
        },
        "userVotes": {},
        "comments": []
      }
    ]
  }
  ```

### 2. Vote on Event
- **Endpoint:** `POST /api/club-life/:id/vote`
- **Access:** Private
- **Description:** Vote up or down on an activity
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Request Body:**
  ```json
  {
    "voteType": "up" // or "down"
  }
  ```
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Vote updated successfully",
    "event": { /* updated event object */ }
  }
  ```

### 3. Add Comment
- **Endpoint:** `POST /api/club-life/:id/comment`
- **Access:** Private
- **Description:** Add comment to club life event
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Request Body:**
  ```json
  {
    "text": "string (required)"
  }
  ```
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Comment added successfully",
    "comment": {
      "id": "comment_id",
      "author": "string",
      "avatar": "string",
      "text": "string",
      "date": "2025-11-15T10:00:00Z"
    },
    "event": { /* updated event object */ }
  }
  ```

---

## 📸 Media Routes
**Base Path:** `/api/media`
**Note:** These are placeholder routes for future Cloudinary integration

### 1. Get All Media
- **Endpoint:** `GET /api/media`
- **Access:** Public
- **Description:** Get all media items
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Media listing endpoint",
    "media": []
  }
  ```

### 2. Upload Media
- **Endpoint:** `POST /api/media/upload`
- **Access:** Private (admin, president, media-responsable)
- **Description:** Upload media file (requires Cloudinary setup)
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Media upload endpoint - Cloudinary integration needed"
  }
  ```

### 3. Delete Media
- **Endpoint:** `DELETE /api/media/:id`
- **Access:** Private (admin, president, media-responsable)
- **Description:** Delete media file
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Media deleted successfully"
  }
  ```

---

## 🤝 Sponsors Routes
**Base Path:** `/api/sponsors`
**Note:** These are placeholder routes for future sponsor management

### 1. Get All Sponsors
- **Endpoint:** `GET /api/sponsors`
- **Access:** Public
- **Description:** Get all sponsors
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Sponsors listing endpoint",
    "sponsors": []
  }
  ```

### 2. Add Sponsor
- **Endpoint:** `POST /api/sponsors`
- **Access:** Private (admin, president, sponsor-manager)
- **Description:** Add new sponsor
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Sponsor created successfully"
  }
  ```

### 3. Update Sponsor
- **Endpoint:** `PUT /api/sponsors/:id`
- **Access:** Private (admin, president, sponsor-manager)
- **Description:** Update sponsor details
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Sponsor updated successfully"
  }
  ```

### 4. Delete Sponsor
- **Endpoint:** `DELETE /api/sponsors/:id`
- **Access:** Private (admin, president, sponsor-manager)
- **Description:** Delete sponsor
- **Headers:** `Authorization: Bearer JWT_TOKEN`
- **Response (200):**
  ```json
  {
    "success": true,
    "message": "Sponsor deleted successfully"
  }
  ```

---

## 🔑 Authorization Roles

### Role Hierarchy
1. **admin** - Full system access
2. **president** - Bureau president
3. **vice-president** - Vice president
4. **events-organizer** - Can manage events
5. **media-responsable** - Can manage media
6. **sponsor-manager** - Can manage sponsors
7. **member** - Regular member (default)

### Access Levels
- **Public:** No authentication required
- **Private:** Requires JWT token in Authorization header
- **Role-based:** Requires specific role(s)

---

## 📝 Common Response Formats

### Success Response
```json
{
  "success": true,
  "message": "Operation successful",
  "data": { /* response data */ }
}
```

### Error Response
```json
{
  "success": false,
  "message": "Error message",
  "error": "Detailed error description",
  "errors": [ /* validation errors array (optional) */ ]
}
```

### Pagination Format
```json
{
  "success": true,
  "count": 20,
  "total": 100,
  "page": 1,
  "pages": 5,
  "data": [ /* array of items */ ]
}
```

---

## 🔒 Authentication

All private routes require a JWT token in the Authorization header:

```
Authorization: Bearer YOUR_JWT_TOKEN
```

Token is obtained from:
- `/api/auth/register` endpoint
- `/api/auth/login` endpoint

Token expires after 7 days by default.

---

## 📊 Field Enum Values
- `GLSI` - Génie Logiciel et Systèmes d'Information
- `IRS` - Ingénierie Réseaux et Systèmes
- `LISI` - Licence Informatique et Systèmes d'Information
- `LAI` - Licence en Architecture Informatique
- `IOT` - Internet of Things
- `LT` - Licence Télécommunications

## 📅 Event Category Enum Values
- `Sport`
- `Podcast`
- `Social Events`
- `Voyage`
- `Social`
- `Training`
- `Other`

## ⚡ Event Status Enum Values
- `draft` - Not published yet
- `published` - Visible to all
- `ongoing` - Currently happening
- `completed` - Finished
- `cancelled` - Cancelled event

---

## 🚀 Rate Limiting

Some endpoints have rate limiting:
- **Avatar upload:** 10 uploads per hour per user

---

## 📌 Notes

1. All dates should be in ISO 8601 format
2. MongoDB ObjectId format required for ID parameters
3. File uploads use `multipart/form-data` encoding
4. WebSocket server runs on separate port (check websocket-server.js)
5. Media and Sponsors routes are placeholders for future implementation

---

**Last Updated:** November 15, 2025
**API Version:** 1.0.0
