css = """<style>
/* Base styles for chat messages */
.chat-message {
    display: flex;
    align-items: center;
    margin-bottom: 10px;
    padding: 10px;
    border-radius: 10px;
    box-shadow: 0px 2px 4px rgba(0, 0, 0, 0.1);
}

/* Avatar styling */
.chat-message .avatar img {
    border-radius: 50%;
    max-height: 78px;
    max-width: 78px;
    object-fit: cover;
    margin-right: 10px;
}

/* Message bubble styling */
.chat-message .message {
    padding: 10px;
    border-radius: 15px;
    font-size: 16px;
    line-height: 1.5;
}

/* Bot message styling */
.bot .message {
    background-color: #e0e0e0;
    color: #333;
}

/* User message styling */
.user .message {
    background-color: #007bff;
    color: #fff;
    text-align: right;
}

/* Responsive design adjustments */
@media screen and (max-width: 768px) {
    .chat-message {
        flex-direction: column;
        align-items: flex-start;
    }

    .chat-message .avatar img {
        margin-bottom: 5px;
    }
}
</style>
"""

bot_template = """
<div class="chat-message bot">
    <div class="avatar">
        <img src="https://scontent-fco2-1.xx.fbcdn.net/v/t39.30808-6/274569813_415097787083389_4474459669791688710_n.png?_nc_cat=110&ccb=1-7&_nc_sid=6ee11a&_nc_ohc=Er-R9k6bZooQ7kNvwEjCARu&_nc_oc=AdnKfLBbu6AsakAN9jyeTrYKUZK_MGQ8gwVUOBLuQMxO3pyemMPT9gRd8mzt45ypecI&_nc_zt=23&_nc_ht=scontent-fco2-1.xx&_nc_gid=VdrxM6aMljTD05Hb4du-dg&oh=00_AfYwcO-6iFOen0Ygils5O2PMHG31mNNKgcsu56zNqn5Txg&oe=68D04D4F" style="max-height: 78px; max-width: 78px; border-radius: 50%; object-fit: cover;">
    </div>
    <div class="message">{{MSG}}</div>
</div>
"""

user_template = """
<div class="chat-message user">
    <div class="avatar">
        <img src="">
    </div>    
    <div class="message">{{MSG}}</div>
</div>
"""
