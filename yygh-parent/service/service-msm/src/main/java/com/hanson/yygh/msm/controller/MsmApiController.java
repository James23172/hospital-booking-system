package com.hanson.yygh.msm.controller;


import com.hanson.yygh.common.result.Result;
import com.hanson.yygh.msm.service.MsmService;
import com.hanson.yygh.msm.utils.RandomUtil;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.redis.core.RedisTemplate;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.concurrent.TimeUnit;
import java.util.HashMap;
import java.util.Map;
import java.security.SecureRandom;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.env.Environment;
/**
 * @author hanson
 * @date 2024/5/28 15:50
 */
@RestController
@RequestMapping("/api/msm")
public class MsmApiController {

    @Autowired
    private MsmService msmService;

    @Autowired
    private RedisTemplate<String,String> redisTemplate;

    @Autowired private Environment environment;
    @Value("${demo.enabled:false}") private boolean demoEnabled;
    private static final SecureRandom RANDOM = new SecureRandom();
    private Result codeResult(String code) {
        if (demoEnabled && environment.acceptsProfiles("local-demo")) {
            Map<String,Object> data = new HashMap<>();data.put("demo",true);data.put("code",code);data.put("expiresIn",120);
            return Result.ok(data).message("本地演示验证码，不发送真实短信");
        }
        return Result.ok();
    }

    //发送手机验证码
    @GetMapping("send/{phone}")
    public Result sendCode(@PathVariable String phone) {
        if (phone == null || !phone.matches("^1[3-9]\\d{9}$")) return Result.fail().message("请输入有效手机号");
        String key = "yygh:login:" + phone;
        //从redis获取验证码，如果获取获取到，返回ok
        // key 手机号  value 验证码
        String code = redisTemplate.opsForValue().get(key);
        if(!StringUtils.isEmpty(code)) {
            return codeResult(code);
        }
        //如果从redis获取不到，
        // 生成验证码，
        code = String.format("%06d", RANDOM.nextInt(1000000));
        //调用service方法，通过整合短信服务进行发送
        boolean isSend = msmService.send(phone,code);
        //生成验证码放到redis里面，设置有效时间
        if(isSend) {
            redisTemplate.opsForValue().set(key,code,2, TimeUnit.MINUTES);
            return codeResult(code);
        } else {
            return Result.fail().message("发送短信失败");
        }
    }
}
