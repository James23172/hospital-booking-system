package com.hanson.yygh.user.api;


import com.hanson.yygh.common.result.Result;
import com.hanson.yygh.common.util.AuthContextHolder;
import com.hanson.yygh.model.user.UserInfo;
import com.hanson.yygh.user.service.UserInfoService;
import com.hanson.yygh.vo.user.LoginVo;
import com.hanson.yygh.vo.user.UserAuthVo;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import javax.servlet.http.HttpServletRequest;
import java.util.Map;
import com.baomidou.mybatisplus.core.conditions.update.UpdateWrapper;

/**
 * @author hanson
 * @date 2024/5/28 12:38
 */
@RestController
@RequestMapping("/api/user")
public class UserInfoApiController {

    @Autowired
    private UserInfoService userInfoService;

    //用户手机号登录接口
    @PostMapping("login")
    public Result login(@RequestBody LoginVo loginVo) {
        Map<String,Object> info = userInfoService.loginUser(loginVo);
        return Result.ok(info);
    }

    //用户认证接口
    @PostMapping("auth/userAuth")
    public Result userAuth(@RequestBody UserAuthVo userAuthVo, HttpServletRequest request) {
        //传递两个参数，第一个参数用户id，第二个参数认证数据vo对象
        userInfoService.userAuth(AuthContextHolder.getUserId(request),userAuthVo);
        return Result.ok();
    }

    //获取用户id信息接口
    @PostMapping("auth/updateBasic")
    public Result updateBasic(@RequestBody Map<String, String> body, HttpServletRequest request) {
        Long userId = AuthContextHolder.getUserId(request);
        if (userId == null || userInfoService.getById(userId) == null)
            return Result.fail().message("请先登录有效账号");
        String nickname = body.get("nickName");
        if (nickname == null || nickname.trim().isEmpty() || nickname.trim().length() > 30)
            return Result.fail().message("昵称请输入1至30个字符");
        userInfoService.update(new UpdateWrapper<UserInfo>().eq("id", userId).set("nick_name", nickname.trim()));
        return Result.ok(userInfoService.getById(userId));
    }

    @GetMapping("auth/getUserInfo")
    public Result getUserInfo(HttpServletRequest request) {
        Long userId = AuthContextHolder.getUserId(request);
        UserInfo userInfo = userInfoService.getById(userId);
        return Result.ok(userInfo);
    }
}
